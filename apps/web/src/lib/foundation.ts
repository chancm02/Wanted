export type Role = {
  role_key: string;
  display_name: string;
  description: string;
  is_active: boolean;
};

export type Category = {
  slug: string;
  name: string;
  description: string;
  sort_order: number;
  is_active: boolean;
};

export type FoundationStatus = {
  status: string;
  roles: number;
  active_categories: number;
  published_requirement_schemas: number;
  requirement_definitions: number;
};

export type FoundationSnapshot = {
  status: FoundationStatus;
  roles: Role[];
  categories: Category[];
  available: boolean;
};

const API_BASE_URL =
  process.env.API_BASE_URL ?? process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export async function getFoundationSnapshot(): Promise<FoundationSnapshot> {
  try {
    const [statusResponse, roleResponse, categoryResponse] = await Promise.all([
      fetch(`${API_BASE_URL}/api/v1/foundation/iteration-2`, { cache: "no-store" }),
      fetch(`${API_BASE_URL}/api/v1/identity/roles`, { cache: "no-store" }),
      fetch(`${API_BASE_URL}/api/v1/categories`, { cache: "no-store" })
    ]);

    if (!statusResponse.ok || !roleResponse.ok || !categoryResponse.ok) {
      throw new Error("Iteration 2 foundation endpoints are not all available.");
    }

    return {
      status: (await statusResponse.json()) as FoundationStatus,
      roles: (await roleResponse.json()) as Role[],
      categories: (await categoryResponse.json()) as Category[],
      available: true
    };
  } catch {
    return {
      status: {
        status: "unavailable",
        roles: 0,
        active_categories: 0,
        published_requirement_schemas: 0,
        requirement_definitions: 0
      },
      roles: [],
      categories: [],
      available: false
    };
  }
}
