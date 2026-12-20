import React from "react";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";

/** Kamerayı karede doğrudan konumlar (saat yok, deterministik). */
export const CameraRig: React.FC<{ pos: number[]; target: number[]; fov: number; roll?: number }> = ({
  pos,
  target,
  fov,
  roll = 0,
}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(pos[0], pos[1], pos[2]);
  camera.up.set(Math.sin(roll), Math.cos(roll), 0);
  camera.lookAt(target[0], target[1], target[2]);
  if (camera.fov !== fov) {
    camera.fov = fov;
  }
  camera.near = 0.1;
  camera.far = 400;
  camera.updateProjectionMatrix();
  return null;
};
