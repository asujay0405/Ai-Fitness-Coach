import ModulePage, { isModuleSlug } from "@/components/stellar/ModulePage";
import { useParams } from "react-router";

export function meta({ params }: { params: { slug?: string } }) {
  const title = isModuleSlug(params.slug)
    ? `STELLALAB · ${params.slug.replace(/-/g, " ")}`
    : "STELLALAB · Module not found";
  return [{ title }];
}

export default function StellarModuleRoute() {
  const { slug } = useParams();
  return <ModulePage slug={slug ?? ""} />;
}
