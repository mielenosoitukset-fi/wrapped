/**
 * Shared layout from the Mielenosoitukset.fi brand book (v1.0): blue carries,
 * orange only highlights; Montserrat headings, Roboto text; one left edge;
 * the wordmark on one line in the same corner; no shadows or gradients.
 * Scenes are still frames with hard cuts, so the numbers can be read.
 */
import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { loadFont as loadMontserrat } from "@remotion/google-fonts/Montserrat";
import { loadFont as loadRoboto } from "@remotion/google-fonts/Roboto";

export const montserrat = loadMontserrat("normal", { weights: ["700", "800"], subsets: ["latin"] }).fontFamily;
export const roboto = loadRoboto("normal", { weights: ["400", "700"], subsets: ["latin"] }).fontFamily;

export const color = {
  blue: "#0033A0",
  orange: "#FF6600",
  white: "#FFFFFF",
};

/** Left edge shared by every text block. */
export const EDGE = 90;

/** Shows its content from frame `at` onwards, without any transition. */
export const From: React.FC<{ at: number; children: React.ReactNode }> = ({ at, children }) => (
  <div style={{ visibility: useCurrentFrame() >= at ? "visible" : "hidden" }}>{children}</div>
);

export const Scene: React.FC<{ children: React.ReactNode; footer?: React.ReactNode; crowd?: boolean }> = ({
  children,
  footer,
  crowd = true,
}) => (
  <AbsoluteFill style={{ background: color.blue, color: color.white, fontFamily: roboto }}>
    {crowd ? (
      <Img src={staticFile("crowd.png")} style={{ position: "absolute", bottom: 0, left: -540, width: 2160 }} />
    ) : null}
    <div style={{ position: "absolute", top: 150, left: EDGE, fontFamily: montserrat, fontWeight: 800, fontSize: 40 }}>
      MIELENOSOITUKSET.FI
    </div>
    <div style={{ position: "absolute", top: 330, left: EDGE, right: EDGE }}>{children}</div>
    {footer ? <div style={{ position: "absolute", left: EDGE, right: EDGE, bottom: 610 }}>{footer}</div> : null}
  </AbsoluteFill>
);

export const Heading: React.FC<{ children: React.ReactNode; size?: number }> = ({ children, size = 84 }) => (
  <div style={{ fontFamily: montserrat, fontWeight: 800, fontSize: size, lineHeight: 1.16 }}>{children}</div>
);

export const Text: React.FC<{ children: React.ReactNode; top?: number }> = ({ children, top = 40 }) => (
  <div style={{ fontSize: 48, lineHeight: 1.45, marginTop: top }}>{children}</div>
);

export const Accent: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <span style={{ color: color.orange }}>{children}</span>
);
