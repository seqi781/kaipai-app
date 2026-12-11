import "./index.css";
import { LanYunjianTransformComposition } from "./LanYunjianTransformComposition";
import { ChaiziComposition } from "./kaipai/Chaizi";

// 开拍: the original 懒 video, and Chaizi: the same for any character (src/kaipai/Chaizi.tsx)
export const RemotionRoot: React.FC = () => (
  <>
    <LanYunjianTransformComposition />
    <ChaiziComposition />
  </>
);
