# Original project conversation

Source: https://chatgpt.com/share/6b12f3d1-d8c8-83e9-aa5c-645bb9ee3c04

Archived on December 4, 2026. This is historical project context, not a current verified network allowlist. Counts, IP ranges, ports, product capabilities, and proposed policy examples below require verification against current vendor documentation before operational use. Proposed future features are not implemented.

```text
Webex IP Space Availability
This is a copy of a shared ChatGPT chat. It won't be added to memory.
Report conversation
You said:
does webex publish their ip space for their applications?
ChatGPT said:

Yes. Cisco Webex publishes its public IP address ranges, network requirements, ports, protocols and required domains for its cloud applications.

There is an important distinction, though, between the IP ranges used for real-time audio/video media and those used for application signaling, authentication and other cloud services. Cisco generally recommends IP-based rules for media traffic and domain-based rules for signaling.

Official Cisco resources

Resource

	

Information published




Network Requirements for Webex Services

	

Media IP ranges, domains, ports and protocols




Webex Calling

	

Calling, SIP, media and device provisioning




Webex Meetings

	

Meeting clients and collaboration devices




Webex for Government

	

FedRAMP-specific IP ranges

Webex Media IPv4 ranges

Cisco currently publishes these 34 subnets, including its dedicated Azure infrastructure for Microsoft Teams video integration. 
Webex Help Center
+1

IPv4 CIDR list

Copy all

4.144.190.0/24

4.152.180.0/24

4.152.214.0/24

4.158.208.0/24

4.175.120.0/24

20.50.235.0/24

20.53.87.0/24

20.57.87.0/24

20.68.154.0/24

20.76.127.0/24

20.108.99.0/24

20.120.238.0/23

23.89.0.0/16

40.119.234.0/24

44.234.52.192/26

48.202.19.0/24

52.232.210.0/24

62.109.192.0/18

64.68.96.0/19

66.163.32.0/19

69.26.160.0/19

114.29.192.0/19

144.196.0.0/16

150.253.128.0/17

163.129.0.0/17

170.72.0.0/16

170.133.128.0/18

172.194.164.0/24

173.39.224.0/19

173.243.0.0/20

207.182.160.0/19

209.197.192.0/19

210.4.192.0/20

216.151.128.0/19

IPv6 ranges
Plain text
2402:2500::/34
2607:fcf0::/34
2a00:a640::/34
Media ports

Protocol

	

Destination port

	

Purpose




UDP

	

5004, 9000

	

Preferred media transport




TCP

	

5004

	

Media fallback




TLS

	

443

	

Media fallback




HTTPS

	

443

	

Application signaling

Could we turn this into a Check Point feed?

Absolutely. I would approach this similarly to the external VPN feed integration we discussed previously.

Create separate feeds for:

Webex_Media_IPv4

Webex_Media_IPv6

Webex_Calling_IPv4

Webex_Device_Provisioning

Webex_Application_Domains

A Python service could retrieve Cisco's published tables daily, validate the CIDRs, detect changes and generate plain-text feeds for Check Point Network Feed objects. Domain-based access would be handled separately.

The only catch: I found Cisco's published HTML tables, but haven't verified an official machine-readable JSON API or downloadable IP feed like Microsoft provides for Microsoft 365.

Scraping the official documentation with validation and last-known-good caching would be a viable alternative to manually maintaining network objects.

You said:
do it
Worked for 19s
ChatGPT said:

I'd build this as a lightweight Webex Dynamic Feed Generator for Check Point, running on a small Linux server or Docker container. No Cisco API key or Check Point management credentials required.

It will retrieve Cisco's official documentation every 24 hours, extract the published network ranges, validate them and generate individual text feeds.

1. Feed architecture

Cisco Webex Documentation

Network Requirements + Calling Port Reference

Python Feed Generator

HTTPS retrieval · Parsing · CIDR validation · Change detection

Media IPv4

Media IPv6

Calling IPv4

Device Provisioning

App Configuration

Application Domains

HTTPS Feed Server

Check Point Security Gateway

Dynamic Network Feed Objects → Access Control Policy
2. Feed endpoints

Feed

	

Current published IP entries




webex_media_ipv4.txt

	

34




webex_media_ipv6.txt

	

3




webex_calling_ipv4.txt

	

17




webex_device_provisioning.txt

	

18




webex_app_config.txt

	

4




webex_application_domains.txt

	

Dynamic




webex_all_ipv4.txt

	

Combined, deduplicated

The IP categories are based on Cisco's official Webex Network Requirements and Calling Port Reference. 
Webex Help Center
+1

3. Download the application

Webex Dynamic Feed Generator v0.1

Python source, Docker configuration and deployment instructions
Download application ZIP

The package includes:

update.py – Cisco documentation retrieval and feed generation.

Dockerfile – Python runtime.

compose.yaml – Updater and NGINX web server.

requirements.txt – Python dependencies.

README.md – Deployment instructions.

4. Deploy it

Extract the ZIP and run:

Bash
cd webex-feed
docker compose up -d --build

Check the update logs:

Bash
docker compose logs -f updater

Test the generated feed:

Bash
curl http://localhost:8080/webex_media_ipv4.txt

The updater runs immediately on startup and every 24 hours thereafter.

5. Safety mechanisms

Since we're feeding IP addresses directly into a firewall policy, I've included several safeguards.

Protection

	

Behavior




CIDR validation

	

Rejects invalid networks




Public IP validation

	

Rejects non-global IP space




Minimum entry count

	

Prevents publishing empty or incomplete feeds




Change threshold

	

Rejects unexpectedly large changes




Last-known-good

	

Retains existing feeds if retrieval or validation fails




Atomic file replacement

	

Prevents reading partially written individual files




Change logging

	

Records added and removed networks




Status endpoint

	

Reports last successful update and entry counts

6. Check Point integration

Once you've deployed the application behind an HTTPS reverse proxy, configure the Network Feed objects in SmartConsole.

Example configuration:

Setting

	

Value




Name

	

Webex_Media_IPv4




Feed URL

	

https://feeds.example.com/webex_media_ipv4.txt




Format

	

Plain text




Update interval

	

60 minutes

Your access policy could look something like this:

Source

	

Destination

	

Services

	

Action




Internal Networks

	

Webex_Media_IPv4

	

UDP 5004, 9000

	

Accept




Internal Networks

	

Webex_Media_IPv4

	

TCP 5004, 443

	

Accept




Internal Networks

	

Webex_Calling_IPv4

	

Required Calling ports

	

Accept

Keep HTTPS application signaling separate using domain or application-based rules.

7. Current limitations

This is a beta implementation. The Python code passes syntax validation, but I haven't tested live Cisco HTML retrieval or integration against a running Check Point gateway. The domain feed is an inventory for review, not a guaranteed complete URL allowlist.

I've also deliberately bound NGINX to localhost until you configure HTTPS and appropriate access restrictions.

8. Where I'd take this next

Rather than making this exclusively a Webex tool, we could turn it into a Cloud Application Feed Manager for Check Point.

Potential providers include Microsoft 365, Cisco Webex, Zoom, AWS, Azure, Google Cloud, Salesforce, Cloudflare and the commercial VPN feeds we previously discussed.

One Docker application, a management dashboard, independently configurable feeds, change history, and standardized endpoints that Check Point gateways could consume directly. That would make a useful customer-facing utility.

ChatGPT can make mistakes. Check important info.
Latest response




Instant
```
