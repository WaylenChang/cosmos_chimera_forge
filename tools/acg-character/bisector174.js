      // When the requested inset exceeds the available upper arm, the
      // two support projections no longer meet at station zero. Blend
      // across one yarn pitch to keep the contact map continuous.
      const blend=smooth26(-.0023,.0023,sArm);
      high160.crossVectors(across,along);
      root160.copy(joints[1].at).addScaledVector(along,sArm-inset)
        .addScaledVector(high160,distanceIn);
      high160.crossVectors(across,fore);
      axis160.copy(joints[1].at).addScaledVector(fore,sArm+inset)
        .addScaledVector(high160,distanceIn);
      root160.lerp(axis160,blend).addScaledVector(across,mid161.dot(across));
