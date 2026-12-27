import React from "react";
import { PALETTE, FONT_FAMILY } from "../themes/designSystem";

interface GlassOverlayProps {
  children: React.ReactNode;
  style?: React.CSSProperties;
  accentBorder?: string;
  padding?: string;
  radius?: number;
}

export const GlassOverlay: React.FC<GlassOverlayProps> = ({
  children,
  style,
  accentBorder,
  padding = "18px 22px",
  radius = 16,
}) => {
  return (
    <div
      style={{
        background: "rgba(9, 9, 11, 0.91)",
        border: `1px solid ${accentBorder ?? PALETTE.borderSubtle}`,
        borderRadius: radius,
        padding,
        boxShadow: "0 18px 48px rgba(0, 0, 0, 0.45), inset 0 1px 0 rgba(255,255,255,0.08)",
        fontFamily: FONT_FAMILY,
        color: PALETTE.softWhite,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
