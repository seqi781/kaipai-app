// 开拍: the template's bridge short (src/videos/bridge, copied from templates/bridge). A new short is a copy of that
// folder under src/videos/<name>/ registered here next to it, as the template's SKILL.md says.
import React from "react";
import {Composition} from "remotion";
import {BridgeShort, BRIDGE_FRAMES} from "./videos/bridge/Bridge";

export const Root: React.FC = () => (
  <>
    <Composition id="BridgeShort" component={BridgeShort} durationInFrames={BRIDGE_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
