# Amemori collar 82

Local viewer study from [81](seat81.md). Open rain82c on 18840 and rain82cpack on 18841 using the Amemori fitting selection. The gallery is Art/_incoming/astraArt18/fitting/rain82c/review.html. Use the wardrobe toggle to restore hair and equipment.

Above local Y 1.36 m the source Kosode vertices averaged about 36% Head weight and the upper lapel about 46%. Inspect JOINTS_0 through each mesh's skin joint list, then average WEIGHTS_0 across all vertices in the region including zeros. The lining and lower lapel also carried Head and Neck influence. Route those influences to UpperChest before building the collar returns. Preserve arm and shoulder contributions. Lower the front wrap and rim together, widen the throat and maintain rear shoulder volume. The upper bound of both lapels in local coordinates drops from 1432 to 1414 mm. Reject 82a for exposed skin across the rear shoulder and 82b for a small exposed patch at the nape.

Run python -B tools/acg-character/check_rain82.py rain82c --pack for both styles at idle, pickup 40% and run frame 9. Restart with python -B tools/acg-character/rain82.py rain82c 18840 --serve or rain82cpack 18841. This only changes Amemori in the local player. No GLB export or adoption. Recheck extreme neck turns and continuous gait separately.
