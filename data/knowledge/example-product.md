# Acme Cloud — Product FAQ

This is a sample knowledge base so the bot works out of the box. Replace the
files in `data/knowledge/` with your own docs, then re-run the ingest script.

## What is Acme Cloud?

Acme Cloud is a hosting platform for small teams. It provides managed
PostgreSQL databases, object storage, and one-click deploys from a Git
repository. It is aimed at startups that want production infrastructure
without hiring a dedicated DevOps engineer.

## Pricing

Acme Cloud has three plans:

- **Starter** — $0/month. One project, 1 GB storage, community support.
- **Pro** — $29/month. Unlimited projects, 50 GB storage, daily backups,
  email support.
- **Business** — $99/month. Everything in Pro plus 500 GB storage, priority
  support, and a 99.9% uptime SLA.

Annual billing gives two months free on the Pro and Business plans.

## Backups

Automatic daily backups are included on the Pro and Business plans. Backups
are retained for 30 days. You can trigger a manual backup at any time from the
dashboard under Project → Database → Backups. Restoring a backup creates a new
database instance so your current data is never overwritten.

## Supported regions

Acme Cloud runs in three regions: Frankfurt (eu-central), Virginia (us-east),
and Singapore (ap-southeast). You choose the region when you create a project,
and it cannot be changed afterwards — to move regions, create a new project and
restore from a backup.

## How do I cancel?

You can cancel any time from Settings → Billing → Cancel plan. Your projects
keep running until the end of the current billing period, after which they are
paused for 14 days and then deleted. Export your data before the grace period
ends.
