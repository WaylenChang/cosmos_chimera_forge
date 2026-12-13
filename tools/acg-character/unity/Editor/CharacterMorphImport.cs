#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using UnityEditor;
using UnityEngine;

namespace Cosmimera.EditorTools
{
    /// <summary>Optional sidecar import after the model and its named FBX take are imported.</summary>
    public static class CharacterMorphImport
    {
        const string Menu = "Assets/ACG/Import selected character morph animation";
        const float TimeTolerance = 0.0001f;

        [Serializable]
        sealed class Manifest
        {
            public int version;
            public string model, model_sha256, take, take_sha256, clip;
            public Track[] tracks;
        }

        [Serializable]
        sealed class Track
        {
            public string node, shape;
            public float[] times, weights;
        }

        [MenuItem(Menu, true)]
        static bool CanImport()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling ||
                Selection.objects.Length != 1 || !(Selection.activeObject is TextAsset))
                return false;
            string path = AssetDatabase.GetAssetPath(Selection.activeObject);
            return path.StartsWith("Assets/", StringComparison.Ordinal) &&
                   path.EndsWith(".morph.json", StringComparison.Ordinal);
        }

        [MenuItem(Menu)]
        static void ImportSelected()
        {
            AnimationClip copy = null;
            try
            {
                if (!CanImport())
                    throw new InvalidOperationException("Select one .morph.json outside Play mode.");
                string path = AssetDatabase.GetAssetPath(Selection.activeObject);
                string folder = path.Substring(0, path.LastIndexOf('/') + 1);
                var data = JsonUtility.FromJson<Manifest>(File.ReadAllText(CheckPath(path)));
                if (data == null || data.version != 1 || data.tracks == null || data.tracks.Length == 0 ||
                    !ValidName(data.clip) || !ValidName(data.model) || !data.model.EndsWith(".fbx", StringComparison.Ordinal))
                    throw new InvalidDataException($"Invalid morph manifest {path}");
                string stem = Path.GetFileNameWithoutExtension(data.model);
                if (!ValidName(stem) || data.take != stem + "@" + data.clip + ".fbx")
                    throw new InvalidDataException($"Invalid model/take pair in {path}");

                string model = folder + data.model, take = folder + data.take;
                Verify(model, data.model_sha256);
                Verify(take, data.take_sha256);
                var root = AssetDatabase.LoadAssetAtPath<GameObject>(model);
                var clips = AssetDatabase.LoadAllAssetsAtPath(take).OfType<AnimationClip>()
                    .Where(c => !c.name.StartsWith("__preview__", StringComparison.OrdinalIgnoreCase)).ToArray();
                if (!root || clips.Length != 1 || clips[0].name != data.clip || !Finite(clips[0].length) ||
                    clips[0].length <= 0 || AnimationUtility.GetCurveBindings(clips[0]).Length == 0)
                    throw new InvalidDataException($"Expected a model and one animated take named {data.clip}");

                var renderers = root.GetComponentsInChildren<SkinnedMeshRenderer>(true);
                copy = UnityEngine.Object.Instantiate(clips[0]);
                copy.name = data.clip;
                copy.hideFlags = HideFlags.None;
                var bindings = new HashSet<EditorCurveBinding>(AnimationUtility.GetCurveBindings(copy));
                foreach (var track in data.tracks)
                {
                    var binding = Resolve(root.transform, renderers, track);
                    if (!bindings.Add(binding))
                        throw new InvalidDataException($"Duplicate or existing curve {binding.path} {binding.propertyName}");
                    AnimationUtility.SetEditorCurve(copy, binding, LinearCurve(track, clips[0].length));
                }
                if (Mathf.Abs(copy.length - clips[0].length) > TimeTolerance)
                    throw new InvalidDataException("Morph curves changed the take duration.");

                // Avoid the Model@clip convention for the standalone copy.
                string output = folder + stem + "_" + data.clip + ".anim";
                if (AssetDatabase.GenerateUniqueAssetPath(output) != output ||
                    Directory.EnumerateFileSystemEntries(Path.GetDirectoryName(CheckPath(path))).Any(file =>
                        string.Equals(Path.GetFileName(file), Path.GetFileName(output), StringComparison.OrdinalIgnoreCase) ||
                        string.Equals(Path.GetFileName(file), Path.GetFileName(output) + ".meta", StringComparison.OrdinalIgnoreCase)))
                    throw new IOException($"Refusing to overwrite {output} or its metadata.");
                AssetDatabase.CreateAsset(copy, output);
                if (AssetDatabase.GetAssetPath(copy) != output)
                    throw new IOException($"Failed to create {output}");
                Debug.Log($"[ACG] Created {output} with {data.tracks.Length} morph curves.", copy);
            }
            catch (Exception error)
            {
                Debug.LogError($"[ACG] Morph import failed.\n{error}");
            }
            finally
            {
                if (copy && !EditorUtility.IsPersistent(copy))
                    UnityEngine.Object.DestroyImmediate(copy);
            }
        }

        static bool ValidName(string value) => !string.IsNullOrWhiteSpace(value) &&
            value == value.Trim() && !value.EndsWith(".", StringComparison.Ordinal) &&
            value.IndexOfAny("\\/:*?\"<>|@".ToCharArray()) < 0 && !value.Any(char.IsControl);

        static string CheckPath(string path)
        {
            string current = Application.dataPath;
            foreach (string part in path.Split('/').Skip(1))
            {
                if (part.Length == 0 || part == "." || part == ".." || part.Contains("\\") || part.Contains(":") ||
                    (File.GetAttributes(current) & FileAttributes.ReparsePoint) != 0)
                    throw new InvalidDataException($"Invalid or linked asset path {path}");
                current = Path.Combine(current, part);
            }
            if (!File.Exists(current) || (File.GetAttributes(current) & FileAttributes.ReparsePoint) != 0)
                throw new InvalidDataException($"Missing or linked file {path}");
            return current;
        }

        static void Verify(string path, string expected)
        {
            using (var file = File.OpenRead(CheckPath(path)))
            using (var sha = SHA256.Create())
            {
                string actual = BitConverter.ToString(sha.ComputeHash(file)).Replace("-", "");
                if (!string.Equals(actual, expected, StringComparison.OrdinalIgnoreCase))
                    throw new InvalidDataException($"SHA-256 mismatch for {path}");
            }
        }

        static EditorCurveBinding Resolve(Transform root, SkinnedMeshRenderer[] renderers, Track track)
        {
            if (track == null || string.IsNullOrWhiteSpace(track.node) || string.IsNullOrWhiteSpace(track.shape))
                throw new InvalidDataException("Missing morph node or shape.");
            var matches = renderers.Where(r => r.name == track.node ||
                (r.sharedMesh && r.sharedMesh.name == track.node)).ToArray();
            if (matches.Length != 1 || !matches[0].sharedMesh)
                throw new InvalidDataException($"Missing or ambiguous renderer {track.node}");
            Mesh mesh = matches[0].sharedMesh;
            if (Enumerable.Range(0, mesh.blendShapeCount).Count(i => mesh.GetBlendShapeName(i) == track.shape) != 1)
                throw new InvalidDataException($"Missing or ambiguous shape {track.node}/{track.shape}");
            string path = AnimationUtility.CalculateTransformPath(matches[0].transform, root);
            if (renderers.Count(r => AnimationUtility.CalculateTransformPath(r.transform, root) == path) != 1)
                throw new InvalidDataException($"Ambiguous renderer path {path}");
            return EditorCurveBinding.FloatCurve(path, typeof(SkinnedMeshRenderer), "blendShape." + track.shape);
        }

        static bool Finite(float value) => !float.IsNaN(value) && !float.IsInfinity(value);

        static AnimationCurve LinearCurve(Track track, float length)
        {
            float[] t = track.times, w = track.weights;
            if (t == null || w == null || t.Length < 2 || t.Length != w.Length || t[0] != 0 ||
                Mathf.Abs(t[t.Length - 1] - length) > TimeTolerance)
                throw new InvalidDataException($"Expected matching keys spanning 0 to {length} for {track.shape}");
            var keys = new Keyframe[t.Length];
            for (int i = 0; i < t.Length; i++)
            {
                float time = i == t.Length - 1 ? length : t[i];
                if (!Finite(t[i]) || !Finite(w[i]) || (i > 0 && (t[i] <= t[i - 1] || time <= t[i - 1])))
                    throw new InvalidDataException($"Invalid morph key {track.node}/{track.shape} at {i}");
                keys[i] = new Keyframe(time, w[i]);
            }
            var curve = new AnimationCurve(keys);
            for (int i = 0; i < keys.Length; i++)
            {
                AnimationUtility.SetKeyBroken(curve, i, true);
                if (i > 0) AnimationUtility.SetKeyLeftTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
                if (i + 1 < keys.Length) AnimationUtility.SetKeyRightTangentMode(curve, i, AnimationUtility.TangentMode.Linear);
            }
            return curve;
        }
    }
}
#endif
