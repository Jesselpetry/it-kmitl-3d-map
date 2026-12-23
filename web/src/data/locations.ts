import camerasYup from "./cameras_yup.json";

export type LocationCategory =
  | "overview"
  | "building"
  | "canteen"
  | "campus";

export type Vec3 = [number, number, number];

export interface MapLocation {
  id: string;
  nameTh: string;
  nameEn: string;
  category: LocationCategory;
  description: string;
  /** Three.js Y-up camera position from cameras_yup.json */
  position: Vec3;
  /** Three.js Y-up camera lookAt target from cameras_yup.json */
  target: Vec3;
  fov: number;
  /** Safe ground-level eye position for First-Person Walk Mode */
  walkSpawn: Vec3;
  /** Initial look target when spawning into Walk Mode */
  walkLookAt: Vec3;
  /** Optional floating 3D pin position on the map */
  pinPosition?: Vec3;
  /** Short label displayed on 3D pin */
  pinLabel?: string;
}

export interface CategoryMeta {
  id: LocationCategory;
  labelTh: string;
  labelEn: string;
}

export const LOCATION_CATEGORIES: CategoryMeta[] = [
  { id: "overview", labelTh: "ภาพรวม", labelEn: "Overview" },
  { id: "building", labelTh: "อาคารคณะไอที", labelEn: "IT Building" },
  { id: "canteen", labelTh: "โรงอาหาร (iT FOOD CENTER)", labelEn: "Canteen" },
  { id: "campus", labelTh: "รอบคณะและถนน", labelEn: "Campus & Roads" },
];

type CameraPresetKey = keyof typeof camerasYup.views;

function cam(key: CameraPresetKey): {
  position: Vec3;
  target: Vec3;
  fov: number;
} {
  const v = camerasYup.views[key];
  return {
    position: [v.loc[0], v.loc[1], v.loc[2]],
    target: [v.target[0], v.target[1], v.target[2]],
    fov: v.fov,
  };
}

export const MAP_LOCATIONS: MapLocation[] = [
  // --- ภาพรวม (Overview) ---
  {
    id: "wide",
    nameTh: "ภาพรวมคณะไอที",
    nameEn: "IT KMITL Overview",
    category: "overview",
    description:
      "มุมมองภาพรวมอาคารคณะเทคโนโลยีสารสนเทศ สจล. ลานด้านหน้า อาคารโรงอาหาร และพื้นที่โดยรอบ",
    ...cam("wide"),
    walkSpawn: [52, 1.65, 22],
    walkLookAt: [30, 5.5, 3],
  },
  {
    id: "aerialGold",
    nameTh: "มุมสูงเห็นเมืองรอบคณะ",
    nameEn: "Aerial Campus & Town",
    category: "overview",
    description:
      "มุมสูงระยะไกลแสดงบริบทเมืองย่านลาดกระบัง ถนนสายหลัก และกลุ่มอาคารโดยรอบคณะเทคโนโลยีสารสนเทศ",
    ...cam("aerialGold"),
    walkSpawn: [52, 1.65, 22],
    walkLookAt: [30, 5.5, 3],
  },
  {
    id: "frontLawn",
    nameTh: "สนามหญ้าหน้าอาคาร",
    nameEn: "Front Lawn",
    category: "overview",
    description:
      "ลานสนามหญ้าด้านหน้าอาคารคณะเทคโนโลยีสารสนเทศ มองเห็นแนวด้านหน้าอาคารและทางเข้าหลักได้อย่างชัดเจน",
    ...cam("frontLawn"),
    walkSpawn: [52, 1.65, 22],
    walkLookAt: [30, 5.5, 3],
    pinPosition: [52, 3.6, 22],
    pinLabel: "สนามหญ้าหน้าคณะ",
  },

  // --- อาคารคณะไอที (IT Building) ---
  {
    id: "entrancePortal",
    nameTh: "ซุ้มทางเข้าหลัก",
    nameEn: "Main Entrance Portal",
    category: "building",
    description:
      "จุดต้อนรับด้านหน้าทางเข้าหลักอาคารคณะเทคโนโลยีสารสนเทศ เชื่อมต่อจากลานด้านหน้าเข้าสู่โถงชั้น 1",
    ...cam("entrancePortal"),
    walkSpawn: [65.5, 1.65, 4.2],
    walkLookAt: [38, 3.2, 3.5],
    pinPosition: [44, 7.8, 3.5],
    pinLabel: "ทางเข้าหลักอาคาร IT",
  },
  {
    id: "lobby",
    nameTh: "โถงชั้น 1 มองไปบันได",
    nameEn: "1F Main Lobby",
    category: "building",
    description:
      "โถงต้อนรับชั้น 1 ภายในอาคารคณะเทคโนโลยีสารสนเทศ มองตรงไปยังพื้นที่โถงกลางและโซนบันไดขึ้นชั้นบน",
    ...cam("lobby"),
    walkSpawn: [31.35, 4.286, -4.13],
    walkLookAt: [11.35, 4.6, -4.13],
    pinPosition: [24, 7.5, -4.13],
    pinLabel: "โถงชั้น 1",
  },
  {
    id: "lobbyEast",
    nameTh: "โถงชั้น 1 มองออกด้านหน้า",
    nameEn: "1F Lobby Looking East",
    category: "building",
    description:
      "มุมมองจากภายในโถงชั้น 1 หันออกไปยังประตูทางเข้าฝั่งตะวันออกและพื้นที่ลานด้านหน้าอาคาร",
    ...cam("lobbyEast"),
    walkSpawn: [18.3, 4.45, -5.7],
    walkLookAt: [35.3, 4.45, -4.7],
  },
  {
    id: "undercroft",
    nameTh: "ลานใต้ถุนอาคาร",
    nameEn: "Building Undercroft",
    category: "building",
    description:
      "พื้นที่โปร่งใต้ถุนอาคารฝั่งตะวันตก ใช้เป็นทางเดินเชื่อมต่อระหว่างโซนอาคารและพื้นที่นั่งพักของนักศึกษา",
    ...cam("undercroft"),
    walkSpawn: [-26.7, 2.3, 7.3],
    walkLookAt: [-0.7, 2.2, -14.7],
    pinPosition: [-15, 5.5, -2],
    pinLabel: "ลานใต้ถุนอาคาร",
  },

  // --- โรงอาหาร (iT FOOD CENTER) ---
  {
    id: "canteenPlaza",
    nameTh: "ลานหน้าโรงอาหาร",
    nameEn: "Canteen Plaza",
    category: "canteen",
    description:
      "ลานทางเดินด้านหน้าโรงอาหาร iT FOOD CENTER เชื่อมต่อจากตัวอาคารคณะไอทีไปยังอาคารโรงอาหาร",
    ...cam("canteenPlaza"),
    walkSpawn: [72.8, 1.7, -39.2],
    walkLookAt: [91.3, 3.2, -35.2],
    pinPosition: [86, 7.2, -36],
    pinLabel: "iT FOOD CENTER",
  },
  {
    id: "canteenEntrance",
    nameTh: "ทางเข้าโรงอาหาร",
    nameEn: "Canteen Entrance",
    category: "canteen",
    description:
      "บริเวณด้านหน้าประตูทางเข้าหลักของโรงอาหาร iT FOOD CENTER พร้อมป้ายชื่ออาคาร",
    ...cam("canteenEntrance"),
    walkSpawn: [80.3, 1.7, -35.6],
    walkLookAt: [93.3, 2.8, -35.6],
  },
  {
    id: "canteenSide",
    nameTh: "ด้านข้างโรงอาหาร",
    nameEn: "Canteen Side View",
    category: "canteen",
    description:
      "มุมมองแนวด้านข้างของอาคารโรงอาหาร iT FOOD CENTER จากเส้นทางเดินระหว่างลานจอดรถกับอาคารคณะ",
    ...cam("canteenSide"),
    walkSpawn: [69.3, 1.7, -5.7],
    walkLookAt: [95.3, 3.4, -32.7],
  },
  {
    id: "canteenHall",
    nameTh: "โถงนั่งทานอาหาร",
    nameEn: "Canteen Dining Hall",
    category: "canteen",
    description:
      "พื้นที่โถงรับประทานอาหารภายในโรงอาหาร iT FOOD CENTER จัดวางโต๊ะที่นั่งสำหรับนักศึกษาและบุคลากร",
    ...cam("canteenHall"),
    walkSpawn: [95.5, 2.9, -23.3],
    walkLookAt: [106.8, 3.0, -37.2],
    pinPosition: [101, 6.2, -29],
    pinLabel: "โถงโรงอาหาร",
  },
  {
    id: "canteenStalls",
    nameTh: "โซนร้านค้าโรงอาหาร",
    nameEn: "Canteen Food Stalls",
    category: "canteen",
    description:
      "แนวเคาน์เตอร์ร้านอาหารและเครื่องดื่มภายในโรงอาหาร iT FOOD CENTER",
    ...cam("canteenStalls"),
    walkSpawn: [102.7, 2.75, -35.3],
    walkLookAt: [102.9, 2.6, -40.7],
  },

  // --- รอบคณะ (Campus & Roads) ---
  {
    id: "westGate",
    nameTh: "ประตูฝั่งตะวันตก",
    nameEn: "West Campus Gate",
    category: "campus",
    description:
      "แนวทางเข้าและเส้นทางสัญจรฝั่งตะวันตกของคณะเทคโนโลยีสารสนเทศ เชื่อมต่อกับพื้นที่ภายในสถาบัน",
    ...cam("westGate"),
    walkSpawn: [-47.7, 1.65, 32.3],
    walkLookAt: [-46.7, 3.5, -24.7],
    pinPosition: [-47, 5.2, 22],
    pinLabel: "ฝั่งตะวันตก",
  },
  {
    id: "eastLotLow",
    nameTh: "ลานจอดรถฝั่งตะวันออก",
    nameEn: "East Parking Lot",
    category: "campus",
    description:
      "พื้นที่ลานจอดรถด้านหน้าฝั่งตะวันออก มองย้อนเข้าสู่ตัวอาคารคณะเทคโนโลยีสารสนเทศ",
    ...cam("eastLotLow"),
    walkSpawn: [97, 1.65, 6.3],
    walkLookAt: [50, 4.5, 2.2],
    pinPosition: [95, 4.2, 6.3],
    pinLabel: "ลานจอดรถตะวันออก",
  },
  {
    id: "chalongKrung",
    nameTh: "ถนนฉลองกรุง",
    nameEn: "Chalong Krung Road",
    category: "campus",
    description:
      "แนวถนนฉลองกรุงด้านหน้าคณะเทคโนโลยีสารสนเทศ ซึ่งเป็นเส้นทางสัญจรหลักผ่านหน้าสถาบัน",
    ...cam("chalongKrung"),
    walkSpawn: [62, 1.65, 39.2],
    walkLookAt: [-60, 3.0, 36],
    pinPosition: [18, 4.5, 38],
    pinLabel: "ถนนฉลองกรุง",
  },
];

export const LOCATION_BY_ID: Record<string, MapLocation> = Object.fromEntries(
  MAP_LOCATIONS.map((loc) => [loc.id, loc])
);

/** Resolve any preset ID (including legacy alias `aerialOut` -> `wide`) */
export function resolveLocationId(id: string | null | undefined): string {
  if (!id) return "wide";
  if (id === "aerialOut") return "wide";
  return LOCATION_BY_ID[id] ? id : "wide";
}

export function getLocation(id: string): MapLocation {
  return LOCATION_BY_ID[resolveLocationId(id)] ?? MAP_LOCATIONS[0];
}
