import React, { useMemo } from "react";
import * as T from "three";
import { ThreeCanvas } from "@remotion/three";
import { useVideoConfig } from "remotion";
import { C } from "../config/film";
import { p, s, mix, View, abs } from "../components/move";
import { barPose } from "../scenes/Bills";
type XYZ = [number, number, number];
const zero: XYZ = [0, 0, 0];
const pitch = 0.508,
  roofAngle = pitch - Math.PI / 2;
export function rig({ f, v, w, h }: View) {
  const tech = f >= 960;
  const orbit = p(f, 531, 710),
    cut = tech ? s(f, 1035, 1112) : 0;
  const yaw = tech ? mix(-0.53, -0.112, cut) : mix(0.13, -0.56, orbit);
  const slope = tech ? mix(0.375, 0.165, cut) : mix(0.23, 0.416, orbit);
  const scale = tech
    ? (v ? 65 : 80) * (1 + 0.062 * cut)
    : (v ? 68 : 78) + 73 * (1 - p(f, 535, 632));
  const cx = tech
    ? v
      ? 511
      : 1202
    : mix(w / 2, v ? 508 : 1254, s(f, 538, 622));
  const cy = tech
    ? v
      ? 824
      : 446
    : mix(h * 0.56, v ? 946 : 524, s(f, 530, 623));
  const rot = new T.Euler(slope, yaw, 0, "XYZ");
  const pt = (x: number, y: number, z: number) => {
    let a = new T.Vector3(x, y - 2.65, z).applyEuler(rot).multiplyScalar(scale);
    return [cx + a.x, cy - a.y] as [number, number];
  };
  return { tech, orbit, cut, yaw, slope, scale, cx, cy, rot, pt };
}
const unitBox = new T.BoxGeometry(1, 1, 1);
const Box = ({
  at,
  d,
  col,
  rot = zero,
  lit = false,
}: {
  at: XYZ;
  d: XYZ;
  col: string;
  rot?: XYZ;
  lit?: boolean;
}) => (
  <mesh geometry={unitBox} position={at} rotation={rot} scale={d}>
    {lit ? (
      <meshBasicMaterial color={col} />
    ) : (
      <meshLambertMaterial color={col} />
    )}
  </mesh>
);
function texture(
  draw: (g: CanvasRenderingContext2D) => void,
  width = 512,
  height = 1024,
) {
  let c = document.createElement("canvas");
  c.width = width;
  c.height = height;
  draw(c.getContext("2d")!);
  let m = new T.CanvasTexture(c);
  m.colorSpace = T.SRGBColorSpace;
  m.anisotropy = 4;
  return m;
}
function Modules(a: View) {
  const { f, w, h, v } = a,
    { cx, cy, yaw, slope, scale, rot, tech } = rig(a);
  const panel = useMemo(
    () =>
      texture((g) => {
        g.fillStyle = "#d9e4f4";
        g.fillRect(0, 0, 512, 1024);
        for (let i = 0; i < 6; i++)
          for (let j = 0; j < 20; j++) {
            let x = 7 + 83 * i,
              y = 8 + j * 50 + (j >= 10 ? 7 : 0);
            let gl = g.createLinearGradient(x, y, x + 81, y + 48);
            gl.addColorStop(0, "#102142");
            gl.addColorStop(1, "#1e3764");
            g.fillStyle = gl;
            g.beginPath();
            g.roundRect(x, y, 81.5, 48.5, 4);
            g.fill();
            g.fillStyle = "#98b9da88";
            for (let k = 1; k < 7; k++) g.fillRect(x + 11.7 * k, y, 0.9, 48);
          }
        let gl = g.createLinearGradient(0, 0, 440, 1024);
        gl.addColorStop(0, "#8bcaf788");
        gl.addColorStop(0.42, "#6096dc16");
        gl.addColorStop(0.68, "#000c251a");
        gl.addColorStop(1, "#03228b33");
        g.fillStyle = gl;
        g.fillRect(0, 0, 512, 1024);
      }),
    [],
  );
  return (
    <>
      {Array.from({ length: 6 }, (_, i) => {
        let t = tech ? 1 : s(f, 480 + i * 2, 548 + i * 2),
          b = barPose(v, i),
          land = tech ? 1 : p(f, 532 + i * 4, 603 + i * 4);
        let mount = new T.Vector3((i - 2.5) * 1.193, 4.598 - 2.65, 2.05)
          .applyEuler(rot)
          .multiplyScalar(scale);
        let m = tech ? 1 : s(f, 501 + i * 3, 539 + i * 3);
        const sx = mix(b.w, 1.151 * scale, t),
          sy = mix(b.h, 2.27 * scale, t);
        const x = mix(b.x, cx + mount.x, t),
          y =
            mix(b.y - b.h / 2, cy - mount.y - (1 - land) * 0.8 * scale, t) -
            Math.sin(t * Math.PI) * (v ? 84 : 138);
        const reflect = (tech ? p(f, 978, 1028) : p(f, 588, 671)) * 8 - 1 - i;
        return (
          <group
            key={i}
            position={[
              x - w / 2,
              h / 2 - y,
              mix(520, mount.z + 0.6 * (1 - land) * scale, t),
            ]}
            rotation={[slope * t, yaw * t, 0]}
          >
            <group rotation={[roofAngle * land, 0, 0]} scale={[sx, sy, scale]}>
              <Box
                d={[1, 1, 0.056]}
                at={[0, 0, 0]}
                col={m > 0.79 ? "#b5c9d8" : i === 5 ? C.red : C.navy}
                lit={m <= 0.79}
              />
              {m > 0 && (
                <mesh position={[0, 0, 0.03]}>
                  <planeGeometry args={[0.979, 0.99]} />
                  <meshBasicMaterial map={panel} transparent opacity={m} />
                </mesh>
              )}
              {reflect > 0 && reflect < 2 && (
                <mesh position={[0, 0, 0.031]}>
                  <planeGeometry />
                  <meshBasicMaterial
                    color="#e1f5ff"
                    transparent
                    opacity={0.35 * Math.sin(reflect * Math.PI)}
                    depthWrite={false}
                  />
                </mesh>
              )}
            </group>
          </group>
        );
      })}
    </>
  );
}
const glass = "#325269",
  stone = "#eeeeea",
  trim = "#384353",
  wood = "#ac633b";
function Window({
  x,
  y,
  z,
  width,
  height,
}: {
  x: number;
  y: number;
  z: number;
  width: number;
  height: number;
}) {
  return (
    <group position={[x, y, z]}>
      <Box at={[0, 0, 0]} d={[width + 0.11, height + 0.12, 0.1]} col={trim} />
      <Box at={[0, 0, 0.058]} d={[width, height, 0.04]} col={glass} />
      {[-1, 0, 1].map((i) => (
        <Box
          key={i}
          at={[(i * width) / 3, 0, 0.093]}
          d={[0.047, height, 0.053]}
          col="#212d3b"
        />
      ))}
      <Box at={[0, height * 0.26, 0.085]} d={[width, 0.044, 0.05]} col={trim} />
      <Box
        at={[0, -height / 2 - 0.08, 0.06]}
        d={[width + 0.24, 0.09, 0.24]}
        col={stone}
      />
    </group>
  );
}
function Palm({ at, size }: { at: XYZ; size: number }) {
  const leaf = useMemo(() => {
    let verts: number[] = [];
    for (let i = 0; i < 14; i++) {
      for (const j of [i, i + 1]) {
        let t = j / 14,
          hh = 1.2 * Math.sin(t * 2.63) - t * 0.83,
          ww = 0.32 * Math.sin(Math.PI * t) * (j % 2 === 0 ? 1 : 0.69);
        verts.push(t * 2.22, hh, -ww, t * 2.22, hh + 0.09, 0, t * 2.22, hh, ww);
      }
    }
    let g = new T.BufferGeometry();
    g.setAttribute("position", new T.Float32BufferAttribute(verts, 3));
    let ix = [];
    for (let i = 0; i < 14; i++) {
      let z = i * 6;
      ix.push(
        z,
        z + 3,
        z + 1,
        z + 1,
        z + 3,
        z + 4,
        z + 1,
        z + 4,
        z + 2,
        z + 2,
        z + 4,
        z + 5,
      );
    }
    g.setIndex(ix);
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <group position={at} scale={size}>
      <mesh position={[0.12, 2.1, 0]} rotation={[0, 0, -0.06]}>
        <cylinderGeometry args={[0.085, 0.16, 4.2, 9]} />
        <meshLambertMaterial color="#9d6948" />
      </mesh>
      {Array.from({ length: 12 }, (_, i) => (
        <group
          key={i}
          position={[0.24, 4.16, 0]}
          rotation={[0, i * 2.4, 0.12 + (i % 4) * 0.17]}
        >
          <mesh geometry={leaf} scale={0.98 - (i % 3) * 0.105}>
            <meshLambertMaterial
              side={T.DoubleSide}
              color={["#24775b", "#4e985b", "#72a752", "#377a43"][i % 4]}
            />
          </mesh>
        </group>
      ))}
    </group>
  );
}
function Roof() {
  const tile = useMemo(
    () =>
      texture(
        (g) => {
          for (let j = 0; j < 14; j++)
            for (let i = 0; i < 38; i++) {
              const x = i * 27,
                y = j * 37;
              let lg = g.createLinearGradient(x, y, x + 27, y);
              for (let [t, c] of [
                [0, "#8b3628"],
                [0.15, "#d35d38"],
                [0.31, "#ef8753"],
                [0.72, "#c35836"],
                [1, "#983e2c"],
              ] as [number, string][])
                lg.addColorStop(t, c);
              g.fillStyle = lg;
              g.fillRect(x, y, 28, 37);
              g.fillStyle = "#521f1888";
              g.fillRect(x, y + 34, 28, 3);
              g.fillStyle = "#ffa86f88";
              g.fillRect(x, y, 28, 2);
            }
        },
        1024,
        512,
      ),
    [],
  );
  return (
    <group>
      {[-1, 1].map((sign) => (
        <group
          key={sign}
          position={[0, 4.411, sign * 1.89]}
          rotation={[pitch * sign, 0, 0]}
        >
          <Box at={[0, -0.1, 0]} d={[9.9, 0.19, 4.37]} col="#a3432b" />
          <mesh position={[0, 0.005, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[9.9, 4.37]} />
            <meshLambertMaterial map={tile} />
          </mesh>
          <Box at={[0, -0.23, 0]} d={[9.88, 0.13, 4.35]} col="#f6f3ee" />
          <Box at={[0, -0.33, 0]} d={[9.7, 0.08, 4.2]} col={trim} />
          {sign === 1 &&
            [-0.77, 0.77].map((z) => (
              <Box
                key={z}
                at={[0, 0.129, z]}
                d={[7.43, 0.178, 0.088]}
                col="#595f6d"
              />
            ))}
          {sign === 1 && (
            <Box
              at={[0.062, 0.035, 0.097]}
              d={[7.19, 0.012, 2.35]}
              col="#6f342a"
            />
          )}
        </group>
      ))}
      <mesh position={[0, 5.468, 0]} rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.11, 0.11, 10.07, 12]} />
        <meshLambertMaterial color="#db7146" />
      </mesh>
      {[-1, 1].map((sign) => (
        <group
          key={sign}
          position={[4.39 * sign, 3.06, 0]}
          rotation={[0, (sign * Math.PI) / 2, 0]}
        >
          <mesh>
            <shapeGeometry
              args={[
                new T.Shape([
                  new T.Vector2(-3.55, 0),
                  new T.Vector2(3.55, 0),
                  new T.Vector2(0, 2.12),
                ]),
              ]}
            />
            <meshLambertMaterial color="#eedcc7" side={T.DoubleSide} />
          </mesh>
          {Array.from({ length: 6 }, (_, i) => (
            <Box
              key={i}
              at={[0, 0.6 + i * 0.11, 0.035]}
              d={[1.35, 0.045, 0.07]}
              col={wood}
            />
          ))}
        </group>
      ))}
    </group>
  );
}
function Appliances({ f }: { f: number }) {
  let active = p(f, 1130, 1195);
  return (
    <group position={[0, 0, 2.48]}>
      <Box
        at={[0, 1.56, -0.68]}
        d={[8.1, 3.05, 0.1]}
        col={active > 0.55 ? "#fff0cf" : "#bdc8d0"}
      />
      <Box at={[0, 0.115, 0.18]} d={[8.75, 0.15, 1.8]} col="#d3a478" />
      <Box at={[-0.27, 1.53, 0.02]} d={[0.095, 2.96, 1.32]} col="#fff9ea" />
      <Box at={[-2.15, 2.52, -0.36]} d={[1.84, 0.45, 0.45]} col="#ffffff" />
      <Box at={[-2.15, 2.39, -0.12]} d={[1.62, 0.078, 0.037]} col="#3f5969" />
      <Box at={[-2.15, 1.43, -0.39]} d={[1.91, 1.065, 0.11]} col="#171f30" />
      <Box
        at={[-2.15, 1.43, -0.32]}
        d={[1.81, 0.959, 0.04]}
        col={active > 0.41 ? "#5edbcc" : "#35405b"}
        lit
      />
      <Box at={[-2.15, 0.52, -0.13]} d={[2.66, 0.61, 0.74]} col={wood} />
      <Box at={[0.64, 1.355, -0.025]} d={[1.05, 2.32, 1.04]} col="#c5d4dd" />
      <Box at={[0.64, 1.655, 0.519]} d={[1.05, 0.04, 0.05]} col={trim} />
      <Box at={[0.263, 1.266, 0.545]} d={[0.05, 0.45, 0.075]} col="#627481" />
      <Box at={[2.936, 0.895, 0]} d={[1.25, 1.407, 1.13]} col="#eaf2f3" />
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[2.936, 0.83, 0.594]}>
        <cylinderGeometry args={[0.469, 0.469, 0.118, 32]} />
        <meshLambertMaterial color="#65788d" />
      </mesh>
      <mesh
        rotation={[0, 0, active * (f - 1140) * 0.095]}
        position={[2.936, 0.83, 0.658]}
      >
        <circleGeometry args={[0.385, 32]} />
        <meshBasicMaterial color="#20344a" />
        <mesh position={[0.185, 0, 0.013]}>
          <circleGeometry args={[0.117, 16]} />
          <meshBasicMaterial color="#7396a7" />
        </mesh>
      </mesh>
      <Box at={[2.57, 1.415, 0.572]} d={[0.34, 0.118, 0.04]} col={trim} />
      <Box at={[2.43, 2.68, -0.086]} d={[0.04, 0.56, 0.04]} col={trim} />
      <mesh position={[2.43, 2.38, -0.086]}>
        <cylinderGeometry args={[0.13, 0.29, 0.28, 20]} />
        <meshBasicMaterial color={active > 0.2 ? "#ffb32c" : "#9e8060"} />
      </mesh>
    </group>
  );
}
function Home(a: View) {
  const { f, w, h } = a,
    { cx, cy, rot, scale, cut, tech } = rig(a);
  const build = tech ? 1 : p(f, 543, 615),
    base = tech ? 1 : p(f, 552, 630),
    shell = tech ? 1 : p(f, 543, 566),
    garden = tech ? 1 : p(f, 552, 577);
  // Expand from the centre of the chart. A zero Y scale collapses the normals.

  return (
    <group position={[cx - w / 2, h / 2 - cy, 0]} rotation={rot} scale={scale}>
      <group position={[0, -2.65, 0]}>
        <group
          visible={base > 0}
          position={[0, -(1 - base) * 3, 0]}
          scale={[
            (0.91 + 0.09 * base) * garden,
            Math.max(0.001, base),
            (0.91 + 0.09 * base) * garden,
          ]}
        >
          <Box at={[0, -0.21, 0]} d={[12.3, 0.31, 9.45]} col="#d1c6af" />
          <Box at={[0, -0.043, 0]} d={[12.34, 0.12, 9.48]} col="#a7c985" />
          <Box at={[0, 0.038, 0.1]} d={[9.65, 0.108, 7.74]} col="#e8e2d8" />
          {[-1, 0, 1].map((i) => (
            <Box
              key={i}
              at={[i * 0.97, 0.055, 4.32]}
              d={[0.88, 0.095, 0.66]}
              col="#f5e8d9"
            />
          ))}
          <Palm at={[-5.05, 0, -2.77]} size={0.976} />
          <Palm at={[5.25, 0, -2.04]} size={0.73} />
          {Array.from({ length: 17 }, (_, i) => (
            <mesh
              key={i}
              position={[i < 8 ? -5.29 : 5.26, 0.28, (i % 8) * 0.68 - 1.65]}
              scale={[0.53, 0.44 + (i % 3) * 0.085, 0.58]}
            >
              <icosahedronGeometry args={[1, 1]} />
              <meshLambertMaterial
                flatShading
                color={["#44895b", "#729e49", "#94bb5c"][i % 3]}
              />
            </mesh>
          ))}
        </group>
        <group
          position={[0, (1 - build) * -0.8, 0]}
          scale={[
            (0.9 + 0.1 * build) * shell,
            build,
            (0.9 + 0.1 * build) * shell,
          ]}
        >
          <Box at={[0, 1.61, -0.86]} d={[8.78, 3.12, 4.72]} col="#f2eade" />
          {[-1, 1].map((i) => (
            <group key={i} position={[i * 4.29, 1.6, 0]}>
              <Box at={[0, 0, 0]} d={[0.22, 3.1, 6.45]} col="#f0e5d6" />
              <group rotation={[0, (i * Math.PI) / 2, 0]}>
                <Window x={0} y={0.12} z={0.124} width={2.15} height={1.56} />
              </group>
            </group>
          ))}
          <Box at={[0, 2.991, 0]} d={[8.87, 0.3, 6.59]} col="#bdafa2" />
          <Box at={[0, 3.068, 0]} d={[8.85, 0.35, 6.58]} col={stone} />
          {cut > 0 && <Appliances f={f} />}
          {cut < 1 && (
            <group position={[0, 0, 3.106]} scale={[1, 1 - cut, 1]}>
              <Box at={[0, 1.526, 0]} d={[8.64, 2.98, 0.2]} col="#fff4de" />
              <Window x={-2.51} y={1.59} z={0.124} width={2.54} height={1.93} />
              <Window x={2.61} y={1.59} z={0.124} width={2.13} height={1.94} />
              <Box at={[0, 1.38, 0.22]} d={[2.15, 2.78, 0.16]} col="#855438" />
              {Array.from({ length: 20 }, (_, i) => (
                <Box
                  key={i}
                  at={[-0.985 + i * 0.104, 1.42, 0.33]}
                  d={[0.055, 2.78, 0.073]}
                  col="#c3895a"
                />
              ))}
              <Box at={[0, 1.283, 0.42]} d={[1.27, 2.43, 0.17]} col="#623820" />
              <Box
                at={[0.417, 1.282, 0.55]}
                d={[0.055, 0.69, 0.048]}
                col="#edd6a5"
              />
              <Box at={[0, 2.77, 0.486]} d={[2.58, 0.14, 1.11]} col={trim} />
            </group>
          )}
        </group>
        <group
          position={[0, (1 - build) * 4.13, 0]}
          scale={[
            (0.9 + 0.1 * build) * shell,
            build,
            (0.94 + 0.06 * build) * shell,
          ]}
        >
          <Roof />
        </group>
      </group>
    </group>
  );
}
export function Model(a: View) {
  const { w, h, f, v } = a,
    { width } = useVideoConfig(),
    { cx, cy, scale, tech } = rig(a);
  return (
    <>
      <div
        style={{
          ...abs(
            cx - 6.75 * scale,
            cy + scale * 1.32,
            14.5 * scale,
            3.82 * scale,
          ),
          background: "radial-gradient(ellipse,#67432e70,transparent 70%)",
          transform: "rotate(6deg)",
          opacity: tech ? 1 : p(f, 561, 622),
        }}
      />
      <div style={abs(0, 0, w, h)}>
        <ThreeCanvas
          width={w}
          height={h}
          dpr={width / w}
          orthographic
          camera={{ zoom: 1, position: [0, 0, 2400], near: 1, far: 5400 }}
          gl={{
            alpha: true,
            antialias: true,
            preserveDrawingBuffer: true,
            toneMapping: T.NoToneMapping,
          }}
          flat
        >
          <hemisphereLight args={["#fffbf6", "#f1e8e4", 1.72]} />
          <directionalLight
            position={[-4, 9, 5]}
            color="#fff4e6"
            intensity={2.28}
          />
          <directionalLight
            position={[6, 4, -4]}
            color="#d0eaff"
            intensity={1.04}
          />
          {(tech || f > 543) && <Home {...a} />}
          <Modules {...a} />
        </ThreeCanvas>
      </div>
    </>
  );
}
