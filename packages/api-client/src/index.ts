/**
 * Typed client for the Masar API. Types are generated from the FastAPI OpenAPI schema
 * (`pnpm gen:api`); CI fails if they drift (`pnpm check:api`). Never edit schema.d.ts by hand.
 */
import createClient from "openapi-fetch";
import type { components, paths } from "./schema";

export type Schemas = components["schemas"];
export type Profile = Schemas["Profile"];
export type PlanPreview = Schemas["PlanPreview"];
export type PlanStep = Schemas["PlanStepOut"];
export type Programme = Schemas["ProgrammeOut"];
export type ProgrammeMatch = Schemas["ProgrammeMatch"];
export type MatchFilters = Schemas["MatchFilters"];
export type Article = Schemas["ArticleOut"];
export type ArticleListItem = Schemas["ArticleListItem"];
export type Organisation = Schemas["OrganisationOut"];
export type Centre = Schemas["CentreOut"];
export type SearchHit = Schemas["SearchHit"];
export type RefItem = Schemas["RefItem"];
export type Governorate = Schemas["GovernorateOut"];
export type Source = Schemas["SourceOut"];
export type Locale = "ar" | "en";

export function masarClient(baseUrl: string, locale: Locale, init?: RequestInit) {
  return createClient<paths>({
    baseUrl,
    headers: { "Accept-Language": locale },
    ...init,
  });
}

export type { paths, components };
