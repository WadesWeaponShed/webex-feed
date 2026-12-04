# Webex Dynamic Feed Generator (beta)

A lightweight Python/Docker service that retrieves Cisco Webex documentation, validates published networks, and serves plain-text feeds for review and potential use with Check Point Network Feed objects. No Cisco API key or Check Point management credentials are required by this application.

## Project context

The complete original discussion, including the original 34 IPv4 subnets, three IPv6 ranges, example ports, architecture, and future ideas, is preserved in [CHAT_REFERENCE.md](CHAT_REFERENCE.md). Source: [shared project chat](https://chatgpt.com/share/6b12f3d1-d8c8-83e9-aa5c-645bb9ee3c04).

The archived lists and counts are a historical snapshot, not a maintained allowlist. Use successful generated feeds and verify current Cisco requirements before deployment. This documentation update does not validate live retrieval or gateway integration.

## Architecture and sources

Cisco documentation → Python HTTPS retrieval → HTML table parsing → CIDR validation and change checks → local feed files → NGINX → your HTTPS reverse proxy → gateway feed objects and access policy.

The updater reads these official pages:

- [Network Requirements for Webex Services](https://help.webex.com/en-us/article/WBX000028782): media networks and application-domain inventory.
- [Webex Calling port reference](https://help.webex.com/en-us/article/b2exve): Calling, device provisioning, and application configuration networks.

This implementation scrapes HTML tables. The original discussion did not verify an official machine-readable JSON API or downloadable feed. Webex Meetings and Webex for Government were mentioned as separate documentation categories; this generator targets commercial Webex, not Government/FedRAMP.

## Package contents

| File | Purpose |
| --- | --- |
| `update.py` | Retrieve, parse, validate, and publish feeds |
| `Dockerfile` | Python 3.12 runtime and recurring updater loop |
| `compose.yaml` | Updater and NGINX services with shared feed directory |
| `requirements.txt` | Requests and Beautiful Soup dependencies |
| `README.md` | Deployment and operational instructions |
| `CHAT_REFERENCE.md` | Original project discussion and historical examples |

## Deploy

Install Docker with Docker Compose, then run from the project directory:

```sh
cd webex-feed
docker compose up -d --build
docker compose logs -f updater
```

The updater runs immediately and then sleeps 86,400 seconds after each attempt. Generated files are persisted in `./feeds`. No feeds are served until the first successful update. NGINX binds only to `127.0.0.1:8080`.

Test locally:

```sh
curl -f http://localhost:8080/webex_media_ipv4.txt
curl -f http://localhost:8080/status.json
```

Put a trusted HTTPS reverse proxy in front of localhost:8080 and restrict access to the intended gateways. Configure TLS, DNS, and access restrictions for your environment; this package does not configure a reverse proxy or certificates.

## Feed endpoints

All paths are relative to the server root. IP feeds contain one validated CIDR per line; domains contain one inventory entry per line.

| Endpoint | Purpose | Count reported in original chat |
| --- | --- | --- |
| `webex_media_ipv4.txt` | Media IPv4 | 34 |
| `webex_media_ipv6.txt` | Media IPv6 | 3 |
| `webex_calling_ipv4.txt` | Calling IPv4 | 17 |
| `webex_device_provisioning.txt` | Device configuration/firmware IPv4 | 18 |
| `webex_app_config.txt` | Webex app configuration IPv4 | 4 |
| `webex_application_domains.txt` | Domain inventory, including explicit wildcards | Dynamic |
| `webex_all_ipv4.txt` | Combined, deduplicated IPv4 categories | Combined |
| `status.json` | Last successful UTC update, counts, and source URLs | N/A |

Counts above are historical, not guaranteed output counts. The domain inventory is for review, not a guaranteed complete URL allowlist or an IP feed. Keep application signaling/authentication separate from media IP rules.

## Validation and operational behavior

- Reject invalid CIDRs, non-global IP space, IPv4 prefixes shorter than /8, and IPv6 prefixes shorter than /16.
- Enforce minimum counts, in the feed order above excluding status: 20, 3, 10, 10, 3, 3, and 20.
- Compare existing files with proposed values. Reject removals exceeding `max(2, old_count * 0.2)` or additions exceeding `max(5, old_count * 0.5)`.
- Log added and removed entries for existing feeds.
- Validate all feeds before starting publication. Retrieval, parsing, or validation failures leave existing feeds in place.
- Replace each individual file atomically. The complete set is not a transaction; an I/O failure during publication can leave a mixture of generations.
- Write `status.json` after feed publication. Monitor its `updated_utc` value and updater logs; an HTTP 200 alone does not establish freshness.

If Cisco changes its HTML or a large change is rejected, review the upstream tables, parser, proposed values, and existing feeds before approving a new baseline. There is no automatic approval or baseline-reset command. Preserve a backup before making manual baseline changes. Avoid deleting the last-known-good files as a blind workaround.

## Check Point integration example

The following is the setup proposed in the original discussion, not a verified procedure for every gateway release. Confirm Network Feed support, exact SmartConsole fields, supported feed format, IPv6 behavior, and service requirements for your gateway version.

After HTTPS deployment, configure an appropriate Network Feed object in SmartConsole. The original example used:

| Setting | Example |
| --- | --- |
| Name | `Webex_Media_IPv4` |
| Feed URL | `https://feeds.example.com/webex_media_ipv4.txt` |
| Format | Plain text |
| Refresh interval | 60 minutes |

The example hostname is a placeholder. The gateway's proposed hourly refresh is separate from the generator's daily update. Add separate objects for supported IP categories as needed; handle domains through suitable domain/application policy mechanisms.

The chat proposed these illustrative least-privilege access rules:

| Source | Destination | Services | Action |
| --- | --- | --- | --- |
| Internal Networks | Webex_Media_IPv4 | UDP 5004, 9000 | Accept |
| Internal Networks | Webex_Media_IPv4 | TCP 5004, 443 | Accept |
| Internal Networks | Webex_Calling_IPv4 | Required Calling ports for your deployment | Accept |

The original port summary described UDP 5004/9000 as preferred media, TCP 5004 and TLS 443 as media fallbacks, and HTTPS 443 as application signaling. Treat this as historical guidance requiring current Cisco verification. Do not infer that the media feed covers all HTTPS signaling. Use least-privilege service rules, not blanket access or an inspection bypass.

## Limitations and testing status

Beta implementation. The original chat reported Python syntax validation only; live Cisco HTML retrieval and integration with a running Check Point gateway were not tested. No generated feeds are bundled as a validated baseline. The parser depends on Cisco table text and structure. Verify IPv6 support on your gateway version. This generator does not create Check Point objects or install policy.

## Future ideas from the discussion

A broader Cloud Application Feed Manager was proposed with a management dashboard, independently configurable feeds, change history, and standardized endpoints. Potential providers included Microsoft 365, Cisco Webex, Zoom, AWS, Azure, Google Cloud, Salesforce, Cloudflare, and commercial VPN feeds. These are roadmap ideas only; they are not implemented in this repository.
