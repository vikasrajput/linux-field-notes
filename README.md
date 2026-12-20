# Linux Field Notes

Practical field notes for understanding Linux and operating Linux estates on Azure and across hybrid environments. The notes start with Linux reference material and expand into the business-critical decisions behind cost, resilience, and operational excellence.

The scope includes Azure-only deployments, Azure with on-premises infrastructure, and Azure with third-party clouds. The emphasis is on connecting system-level knowledge to workload outcomes and repeatable estate management, rather than treating each host in isolation.

## Start here

The [Linux System Map](reference/Linux-System-Map.md) is the entry point to the current reference notes. It links to guides covering core subsystems and administration domains, including configuration, observability, and reliability.

The published notes are a subsite at [vikasrajput.github.io/linux-field-notes/](https://vikasrajput.github.io/linux-field-notes/). The Jekyll `baseurl` in `_config.yml` must match that path. The sidebar links to the main portfolio. Reference links use Markdown source paths so GitHub displays them correctly; Jekyll converts them to the published page URLs. Reference pages inherit the Chirpy layout from the defaults in `_config.yml`; keep each page's front-matter title aligned with its Markdown heading.

## Build and deployment

The site uses the Chirpy 7.6.0 theme with Jekyll. Install the pinned dependencies with `bundle install`, then build locally with `JEKYLL_ENV=production bundle exec jekyll build` and check reference pages with `python3 tests/check_site.py`. GitHub Pages deploys through `.github/workflows/pages.yml`; set the repository's Pages source to **GitHub Actions**.

## Direction and planned coverage

The Linux reference notes are the foundation. Broader coverage will build on them in these areas:

| Area | Questions the notes will address |
|---|---|
| Linux on Azure | How do Linux workloads interact with Azure compute, storage, networking, identity, and platform services? |
| Cost and efficiency | How do sizing, utilization, pricing choices, storage, and data transfer affect workload cost and total cost of ownership? |
| Resilience | How do availability requirements, failure domains, backups, tested recovery, and disaster recovery shape designs across cloud and hybrid environments? |
| Operational excellence | How do teams standardize provisioning, patching, monitoring, incident response, and safe day-to-day operations? |
| Estate visibility | How do teams maintain an inventory of systems, ownership, dependencies, versions, configuration, and health across environments? |
| Change and management at scale | How do teams track changes, detect drift, govern access and policy, and roll out updates with controlled risk and rollback? |
| Hybrid operating models | What should be consistent across Azure, on-premises, and third-party clouds, and where do platform differences require distinct approaches? |

These are planned areas of coverage, not a claim that the corresponding guides already exist. The goal is to connect technical observations to explicit tradeoffs, operational practices, and business impact.

## License

This project is licensed under the [MIT License](LICENSE).