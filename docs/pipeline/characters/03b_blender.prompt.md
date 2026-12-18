<!-- COSMI-PIPELINE/3:blender -->
# Blender Image-to-3D｜{{subject_label}}
{{model_input}}
參數：{{parameters_path}}
輸出：{{output_path}}/
{{rig_plan}}
{{action_plan}}
For independent art, follow docs/pipeline/characters/static-fitting.md#independent-art. Keep the production plan below out of the artist brief. Integrate on a separate copy.
For game delivery follow `skeleton_actions.md` for rig naming, sockets, animation IDs, driver parameters and transitions. Preserve the approved face, clothing and accessories. Procedural NPCs remain on `NpcMeshes`.
依 blender-anime-character 技能逐件確認衣物、吊掛飾物及髮束的固定端與自由端，測試世界重力、運動慣性、回擺及穿模，並驗證匯出動畫。
Review each character against its own approved views at fixed exposure. Measure secondary motion per outfit before updating the catalog.
檢查各視角、關節變形與貼圖，重開 .blend 並重匯入 .glb 驗證。
交付 models/{{asset_id}}.blend、models/{{asset_id}}.glb、rig/、animations/、previews/ 與 manifest.json。
