# KohraRelay: fog-proof train connections for students

> *Kohra* means fog. KohraRelay tells a student whether they will make a connecting train on a foggy winter night, and keeps their parents updated with Hindi voice messages so nobody has to keep calling.

**Built for:** WeMakeDevs x AWS Builder Center, Winter Hacks 2026 (team E-solo)

## The problem
In December and January, dense fog in North India delays trains by hours. A student going home for the holidays often changes trains (for example Delhi to Kanpur to Patna). When the first train runs late they cannot tell whether they will make the second one, tracking updates are stale, their phone battery is low, and their parents keep calling.

## What it does
The student enters both trains. The app shows one status:

| Status | Meaning |
|---|---|
| Green | You will make it. Relax. |
| Amber | It is tight. Go straight to the platform. |
| Red | You will miss it. Shows next trains and retiring-room information. |

Parents open a no-login link and get a short **Hindi voice message** (Amazon Polly) each time the status changes.

## The hard part: alerting on patchy data
```
spare = (second train departure - first train arrival - delay)
        - platform change time - safety padding

padding = 15 min if the delay data is older than 10 min, else 5 min
Green: spare > 30    Amber: 0 to 30    Red: spare < 0
```
- **Stale data pushes the status toward Amber** (bigger padding), and the UI shows how old the data is.
- **Hysteresis:** the status only leaves Green after two consecutive worse readings, so alerts do not flip-flop on noisy data.
- Logic lives in `backend/src/status.py` and is unit-testable without AWS (`backend/tests/test_status.py`).

## Architecture
```mermaid
flowchart LR
  S[Student web app<br/>AWS Amplify] -->|HTTPS| G[API Gateway]
  P[Parent page<br/>no login] -->|HTTPS| G
  G --> L[Lambda functions]
  E[EventBridge schedule<br/>every 5 min] --> C[Lambda: check all trips]
  L --> D[(DynamoDB)]
  C --> D
  C -->|status changed| Y[Amazon Polly<br/>Hindi voice Kajal]
  L -->|status changed| Y
  Y --> B[(S3 audio bucket)]
  B -->|presigned URL| P
```

## How AWS is used
**AWS open source:** AWS SAM CLI defines, builds and deploys the whole backend from one `template.yaml`.

**AWS services:** AWS Lambda (Python 3.12), Amazon API Gateway (HTTP API), Amazon DynamoDB (on-demand), Amazon EventBridge (5-minute schedule), Amazon Polly (neural Hindi voice), Amazon S3 (private audio bucket, 7-day lifecycle, presigned URLs), AWS Amplify (front-end hosting), IAM and CloudFormation (via SAM).

## Repository layout
```
backend/   SAM app: template.yaml, src/ (Lambdas), events/, tests/
web/       React UI in a single index.html (no build step)
```

## Run it yourself
1. Backend: `cd backend && sam build && sam deploy --guided --region ap-south-1`
2. Copy the `ApiUrl` output into the `API` constant at the top of `web/index.html`.
3. Host `web/` on Amplify (drag and drop) or open `web/index.html` locally.
4. Try it: create a trip, then press **Simulate next update** to watch Green, Amber, Red. Open the parent link on a second device to hear the Hindi message.

API details are in `backend/README.md`.

## Honest limitations
- The train delay feed is **simulated** (`SCENARIO` in `backend/src/status.py`) behind a single function, `get_reading()`, so a real data source can be swapped in. There is no free official live train API.
- The next-train and retiring-room suggestions in the Red state are sample data.
- Parent updates are delivered as a voice message on a web page, not SMS.


