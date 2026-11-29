// The real policy pages this project was built and tested against (see docs/sources.md).
// Each entry is exactly the argument list of register_watch(name, url, kind, clauses), in order;
// clauses is passed as a JSON string.

export const WATCHES = [
  {
    key: "steam",
    name: "Steam Refunds",
    url: "https://store.steampowered.com/steam_refunds/",
    kind: "refund",
    clauses: [
      {"name": "refund_window_days", "type": "int", "unit": "day", "hint": "days of purchase", "material": true},
      {"name": "playtime_limit_hours", "type": "int", "unit": "hour", "hint": "played for less than", "material": true},
      {"name": "subscription_refund_hours", "type": "int", "unit": "hour", "hint": "hours of the initial purchase", "material": false},
    ],
  },
  {
    key: "gumroad",
    name: "Gumroad pricing",
    url: "https://gumroad.com/pricing",
    kind: "fees",
    clauses: [
      {"name": "fee_percent", "type": "decimal", "unit": "%", "hint": "Per transaction for all sales", "material": true},
      {"name": "fixed_fee_usd", "type": "decimal", "unit": "$", "hint": "Per transaction for all sales through", "material": true},
      {"name": "discover_fee_percent", "type": "decimal", "unit": "%", "hint": "discover marketplace", "material": true},
      {"name": "merchant_of_record", "type": "bool", "hint": "merchant of record", "material": false},
    ],
  },
  {
    key: "github",
    name: "GitHub Terms of Service",
    url: "https://docs.github.com/en/site-policy/github-terms/github-terms-of-service",
    kind: "terms",
    clauses: [
      {"name": "governing_law", "type": "enum", "hint": "governed by", "material": true, "options": ["California", "Delaware", "New York", "Washington", "England and Wales", "Ireland"]},
      {"name": "arbitration_required", "type": "bool", "hint": "arbitration", "absent": "false", "material": true},
      {"name": "notice_days_material_changes", "type": "int", "unit": "day", "hint": "notice of material changes", "material": true},
      {"name": "invoice_payment_days", "type": "int", "unit": "day", "hint": "invoice date", "material": false},
      {"name": "data_deletion_days", "type": "int", "unit": "day", "hint": "days of cancellation", "material": false},
    ],
  },
  {
    key: "ddg",
    name: "DuckDuckGo Privacy Policy",
    url: "https://duckduckgo.com/privacy",
    kind: "privacy",
    clauses: [
      {"name": "data_sold_to_third_parties", "type": "bool", "hint": "sell your personal information", "material": true},
    ],
  },
];

export const watchArgs = (w) => [w.name, w.url, w.kind, JSON.stringify(w.clauses)];
