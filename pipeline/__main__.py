import argparse
import json
from pathlib import Path

import yaml
from pydantic import ValidationError

from .schema import load_brief


def main() -> None:
    parser = argparse.ArgumentParser(description="Validate a campaign YAML brief.")
    parser.add_argument("brief", type=Path)
    parser.add_argument("--resolve", choices=["mock", "openai"])
    parser.add_argument("--export", choices=["outputs", "hub"])
    parser.add_argument("--allow-paid", action="store_true", help="Permit billable OpenAI requests")
    args = parser.parse_args()
    try:
        campaign = load_brief(args.brief)
    except ValidationError as exc:
        errors = []
        for error in exc.errors():
            field = ".".join(map(str, error["loc"])) or "brief"
            errors.append(f"{field}: {error['msg']}")
        parser.error("\n".join(errors))
    except yaml.YAMLError as exc:
        parser.error(f"Invalid YAML: {exc}")
    except (OSError, UnicodeError) as exc:
        parser.error(f"Cannot read brief: {exc}")

    if args.export and not args.resolve:
        parser.error("Choose --resolve mock or --resolve openai for export.")
    if args.resolve:
        from .assets import resolve
        from .providers import Mock, OpenAIImages

        provider = Mock() if args.resolve == "mock" else OpenAIImages(allow_paid=args.allow_paid)
        result = resolve(campaign, provider, Path.cwd())
        if args.export and not result["metrics"]["failures"]:
            from .compose import AssetError, export
            try:
                export(campaign, result, Path.cwd(), hub=args.export == "hub")
            except (AssetError, OSError) as exc:
                parser.error(f"Export failed: {exc}")
        print(json.dumps(result, indent=2))
        if result["metrics"]["failures"]:
            raise SystemExit(1)
        return

    print(f"Validated {campaign.campaign_id} | {campaign.market.region} "
          f"({campaign.market.locale}) | {len(campaign.products)} products")


if __name__ == "__main__":
    main()
