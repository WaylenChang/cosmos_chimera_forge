#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;

namespace Cosmimera.EditorTools
{
    /// <summary>
    /// Optional, manual importer. Select the package manifest in the Project window.
    /// Unity must already recognize the listed FBXs. Only their import settings change.
    /// Reimport is not transactional. On failure the log names the attempted assets.
    /// </summary>
    public static class CharacterPackageImport
    {
        const string Menu = "Assets/ACG/Import selected character package";
        const string Root = "Assets/_Project/Art/Characters/";

        [Serializable]
        sealed class ClipEntry
        {
            public string name;
            public string file;
        }

        [Serializable]
        sealed class Manifest
        {
            public int version;
            public string id;
            public string rig;
            public string model;
            public ClipEntry[] clips;
        }

        [MenuItem(Menu, true)]
        static bool CanImport()
        {
            if (EditorApplication.isPlayingOrWillChangePlaymode || EditorApplication.isCompiling ||
                Selection.objects.Length != 1 || !(Selection.activeObject is TextAsset))
                return false;
            string path = AssetDatabase.GetAssetPath(Selection.activeObject);
            return path.StartsWith(Root, StringComparison.Ordinal) &&
                   path.EndsWith("_acg.unity.json", StringComparison.Ordinal);
        }

        [MenuItem(Menu)]
        static void ImportSelected()
        {
            var attempted = new List<string>();
            try
            {
                if (!CanImport())
                    throw new InvalidOperationException("Select exactly one ACG manifest outside Play mode.");

                string path = AssetDatabase.GetAssetPath(Selection.activeObject);
                Manifest manifest = Preflight(path, out string folder, out ModelImporterAnimationType rig);
                string model = folder + manifest.model;
                attempted.Add(model);
                Avatar avatar = ImportModel(model, rig);
                foreach (ClipEntry clip in manifest.clips)
                {
                    string animation = folder + clip.file;
                    attempted.Add(animation);
                    ImportClip(animation, clip.name, rig, avatar);
                }
                Debug.Log($"[ACG] {manifest.id} imported {manifest.rig} model and {manifest.clips.Length} clips.");
            }
            catch (Exception error)
            {
                string state = attempted.Count == 0
                    ? "Preflight stopped before any importer changes."
                    : "Reimport may be partial. Inspect the importer metadata for " + string.Join(", ", attempted);
                Debug.LogError($"[ACG] {state}\n{error}");
            }
        }

        static Manifest Preflight(string path, out string folder, out ModelImporterAnimationType rig)
        {
            string file = Path.GetFileName(path);
            string id = file.Substring(0, file.Length - "_acg.unity.json".Length);
            if (!Regex.IsMatch(id, @"\Achr_[A-Za-z0-9][A-Za-z0-9_-]*\z"))
                throw new InvalidDataException($"Unexpected character ID in {path}");
            folder = Root + id + "/ACG/";
            string stem = id + "_acg";
            if (path != folder + stem + ".unity.json")
                throw new InvalidDataException($"Unexpected package location {path}");

            string full = CheckPath(path);
            Manifest manifest = JsonUtility.FromJson<Manifest>(File.ReadAllText(full));
            if (manifest == null || manifest.version != 1 || manifest.id != id ||
                manifest.model != stem + ".fbx" || manifest.clips == null)
                throw new InvalidDataException($"Expected version 1, matching id, model and clips array in {path}");
            switch (manifest.rig)
            {
                case "Generic": rig = ModelImporterAnimationType.Generic; break;
                case "Humanoid": rig = ModelImporterAnimationType.Human; break;
                default: throw new InvalidDataException($"Unsupported rig in {path}");
            }

            var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (ClipEntry clip in manifest.clips)
            {
                if (clip == null || string.IsNullOrWhiteSpace(clip.name) ||
                    !Regex.IsMatch(clip.name, @"\A[A-Za-z0-9_][A-Za-z0-9_ .-]*\z") ||
                    clip.name != clip.name.TrimEnd(' ', '.') ||
                    clip.name.StartsWith("__preview__", StringComparison.OrdinalIgnoreCase) ||
                    clip.file != stem + "@" + clip.name + ".fbx")
                    throw new InvalidDataException($"Invalid clip or filename in {path}: {clip?.file}");
                if (!names.Add(clip.name))
                    throw new InvalidDataException($"Duplicate clip name {clip.name} in {path}");
            }

            // Resolve every importer and take before changing even the main model.
            RequireImporter(folder + manifest.model);
            foreach (ClipEntry clip in manifest.clips)
            {
                string asset = folder + clip.file;
                ModelImporter importer = RequireImporter(asset);
                RequireSingleTake(importer, asset);
                if (importer.clipAnimations.Length > 1)
                    throw new InvalidDataException($"Refusing to replace multiple configured clips in {asset}");
            }
            return manifest;
        }

        static string CheckPath(string asset)
        {
            // Names were matched against exact package-relative templates. Also reject
            // symbolic links and junctions in both the asset and its directory chain.
            string root = Path.GetFullPath(Application.dataPath);
            string current = root;
            if (!asset.StartsWith("Assets/", StringComparison.Ordinal) ||
                (File.GetAttributes(root) & FileAttributes.ReparsePoint) != 0)
                throw new InvalidDataException($"Invalid asset root for {asset}");
            foreach (string segment in asset.Substring("Assets/".Length).Split('/'))
            {
                if (segment.Length == 0 || segment == "." || segment == ".." ||
                    segment.IndexOfAny(new[] { '\\', ':' }) >= 0)
                    throw new InvalidDataException($"Invalid asset path {asset}");
                current = Path.Combine(current, segment);
                if ((File.GetAttributes(current) & FileAttributes.ReparsePoint) != 0)
                    throw new InvalidDataException($"Linked asset or directory rejected: {current}");
            }
            if (!File.Exists(current))
                throw new FileNotFoundException($"Missing package file {asset}");
            return current;
        }

        static ModelImporter RequireImporter(string asset)
        {
            string metadata = CheckPath(asset) + ".meta";
            if (!File.Exists(metadata) ||
                (File.GetAttributes(metadata) & (FileAttributes.ReadOnly | FileAttributes.ReparsePoint)) != 0)
                throw new IOException($"Expected existing, writable, unlinked metadata for {asset}");
            var importer = AssetImporter.GetAtPath(asset) as ModelImporter;
            if (importer == null || importer.assetPath != asset)
                throw new InvalidDataException($"Expected a ModelImporter at exactly {asset}");
            return importer;
        }

        static ModelImporterClipAnimation RequireSingleTake(ModelImporter importer, string asset)
        {
            var takes = importer.defaultClipAnimations;
            if (takes == null || takes.Length != 1 || takes[0] == null)
                throw new InvalidDataException($"Expected exactly one detectable take in {asset}, found {takes?.Length ?? 0}");
            return takes[0];
        }

        static Avatar ImportModel(string path, ModelImporterAnimationType rig)
        {
            ModelImporter importer = RequireImporter(path);
            importer.animationType = rig;
            importer.avatarSetup = ModelImporterAvatarSetup.CreateFromThisModel;
            importer.importBlendShapes = true;
            importer.importAnimation = false;
            importer.SaveAndReimport();

            importer = RequireImporter(path);
            var avatar = AssetDatabase.LoadAssetAtPath<Avatar>(path);
            if (importer.animationType != rig || importer.importAnimation || !importer.importBlendShapes ||
                importer.avatarSetup != ModelImporterAvatarSetup.CreateFromThisModel ||
                avatar == null || !avatar.isValid || avatar.isHuman != (rig == ModelImporterAnimationType.Human))
                throw new InvalidDataException($"Model or Avatar validation failed after reimport of {path}");
            if (!AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>().Any(m => m.blendShapeCount > 0))
                Debug.LogWarning($"[ACG] Blend shape import enabled but no mesh with blend shapes was found in {path}");
            return avatar;
        }

        static void ImportClip(string path, string name, ModelImporterAnimationType rig, Avatar avatar)
        {
            ModelImporter importer = RequireImporter(path);
            var take = RequireSingleTake(importer, path);
            importer.animationType = rig;
            importer.avatarSetup = ModelImporterAvatarSetup.CopyFromOther;
            importer.sourceAvatar = avatar;
            importer.importAnimation = true;
            take.name = name;
            importer.clipAnimations = new[] { take };
            importer.SaveAndReimport();

            importer = RequireImporter(path);
            var clips = AssetDatabase.LoadAllAssetsAtPath(path).OfType<AnimationClip>()
                .Where(c => !c.name.StartsWith("__preview__", StringComparison.OrdinalIgnoreCase)).ToArray();
            if (importer.animationType != rig || !importer.importAnimation ||
                importer.avatarSetup != ModelImporterAvatarSetup.CopyFromOther || importer.sourceAvatar != avatar ||
                clips.Length != 1 || clips[0].name != name ||
                clips[0].isHumanMotion != (rig == ModelImporterAnimationType.Human))
                throw new InvalidDataException($"Expected one {rig} clip named {name} linked to the model Avatar in {path}");
        }
    }
}
#endif
