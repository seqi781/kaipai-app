// 开拍: remocn's five whole-video templates (https://github.com/remocn/remocn, MIT), each a composition whose
// props are the template's own props (see its content.ts / index.tsx in registry/remocn-templates/<id>/).
import { Composition } from "remotion";
import {
  BrandGuidelines,
  brandGuidelinesConfig,
} from "@/registry/remocn-templates/brand-guidelines";
import {
  FomoLimitOrders,
  fomoLimitOrdersConfig,
} from "@/registry/remocn-templates/fomo-limit-orders";
import {
  LaunchAnything,
  launchAnythingConfig,
} from "@/registry/remocn-templates/launch-anything";
import {
  ReleaseTeaser,
  releaseTeaserConfig,
} from "@/registry/remocn-templates/release-teaser";
import {
  WorkflowConsole,
  workflowConsoleConfig,
} from "@/registry/remocn-templates/workflow-console";

type Cfg = { durationInFrames: number; fps: number; compositionWidth: number; compositionHeight: number };
const size = (c: Cfg) => ({
  durationInFrames: c.durationInFrames,
  fps: c.fps,
  width: c.compositionWidth,
  height: c.compositionHeight,
});

export const RemotionRoot: React.FC = () => (
  <>
    <Composition id="launch-anything" component={LaunchAnything as React.FC<Record<string, unknown>>}
      {...size(launchAnythingConfig)} defaultProps={{}} />
    <Composition id="release-teaser" component={ReleaseTeaser as React.FC<Record<string, unknown>>}
      {...size(releaseTeaserConfig)} defaultProps={{}} />
    <Composition id="brand-guidelines" component={BrandGuidelines as React.FC<Record<string, unknown>>}
      {...size(brandGuidelinesConfig)} defaultProps={{}} />
    <Composition id="workflow-console" component={WorkflowConsole as React.FC<Record<string, unknown>>}
      {...size(workflowConsoleConfig)} defaultProps={{}} />
    <Composition id="fomo-limit-orders" component={FomoLimitOrders as React.FC<Record<string, unknown>>}
      {...size(fomoLimitOrdersConfig)} defaultProps={{}} />
  </>
);
