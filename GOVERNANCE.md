<!-- markdownlint-disable MD003 -->
Golden Grid Ontology Governance
---

<details>
<summary>Table of contents</summary>
- [Core Principles](#core-principles)
  - [1. Open Communication](#1-open-communication)
  - [2. Transparency](#2-transparency)
  - [3. Adaptability](#3-adaptability)
- [Governance Structure](#governance-structure)
  - [Maintainers](#maintainers)
  - [Contributors](#contributors)
  - [Advisory Board](#advisory-board)
- [Change Process](#change-process)
  - [1. Identifying Need for Change](#1-identifying-need-for-change)
  - [2. Proposal Development](#2-proposal-development)
  - [3. Review Process](#3-review-process)
  - [4. Decision Making](#4-decision-making)
- [Quality Standards](#quality-standards)
  - [Code Standards](#code-standards)
  - [Documentation Standards](#documentation-standards)
  - [Semantic Standards](#semantic-standards)
- [Extension Mechanism](#extension-mechanism)
  - [Official Extensions](#official-extensions)
  - [Custom Extensions](#custom-extensions)
- [Version Management](#version-management)
  - [Semantic Versioning](#semantic-versioning)
  - [Release Schedule](#release-schedule)
  - [Migration Support](#migration-support)
- [Conflict Resolution](#conflict-resolution)
  - [Technical Disputes](#technical-disputes)
  - [Semantic Disputes](#semantic-disputes)
  - [Example: "Revenue" Definition](#example-revenue-definition)
- [Community Engagement](#community-engagement)
  - [Communication Channels](#communication-channels)
  - [Recognition](#recognition)
- [Implementation Timeline](#implementation-timeline)
  - [Phase 1: Foundation (Months 1-3)](#phase-1-foundation-months-1-3)
  - [Phase 2: Growth (Months 4-6)](#phase-2-growth-months-4-6)
  - [Phase 3: Maturity (Months 7-12)](#phase-3-maturity-months-7-12)
- [Success Metrics](#success-metrics)
  - [Adoption](#adoption)
  - [Community Health](#community-health)
  - [Technical Quality](#technical-quality)
- [Contact](#contact)

</details>
This document outlines the governance structure for the Golden Grid DER Ontology, ensuring it remains open, adaptable, and useful for all stakeholders while maintaining quality and consistency.

# Core Principles

## 1. Open Communication

- The ontology is a **language for communication** between systems, not a rigid standard
- All stakeholders can propose additions when they encounter communication barriers
- Changes are evaluated based on improving interoperability, not enforcing specific approaches

## 2. Transparency

- All changes are publicly visible through git history
- Discussions happen in open GitHub issues and pull requests
- Decision rationale is documented for future reference

## 3. Adaptability

- The ontology must evolve with technology and policy changes
- New concepts can be added without breaking existing implementations
- Deprecated concepts are marked but retained for backwards compatibility

# Governance Structure

## Maintainers

- **Core Maintainers** (2-3 people): Merge privileges, architectural decisions
- **Domain Maintainers**: Subject matter experts for specific areas
  - DER Physics & Engineering
  - Tariffs & Rate Design
  - Policy & Regulation
  - Data Formats & APIs

## Contributors

- Anyone can propose changes via pull requests
- Contributors retain attribution for their additions
- Regular contributors may be invited as domain maintainers

## Advisory Board

- Representatives from key stakeholder groups:
  - Utilities
  - DER vendors
  - Policy organizations
  - Academic researchers
  - Open source community

# Change Process

## 1. Identifying Need for Change

When you encounter a concept that cannot be expressed in the current ontology:

```yaml
Issue Template:
- What are you trying to communicate?
- What systems need to exchange this information?
- Current workaround (if any)
- Proposed addition/change
```

## 2. Proposal Development

- Open a GitHub issue with the need description
- Discuss with community to refine proposal
- Create pull request with:
  - Schema changes
  - Documentation updates
  - Example usage
  - Migration guide (if breaking change)

## 3. Review Process

- **Technical Review**: Does it work correctly?
- **Semantic Review**: Is the meaning clear?
- **Compatibility Review**: Impact on existing users?
- **Domain Review**: Approval from relevant domain maintainer

## 4. Decision Making

- **Minor additions** (new enum values, optional fields): 1 maintainer approval
- **Structural changes**: 2 maintainer approvals + 1 week comment period
- **Breaking changes**: Advisory board consultation + migration plan

# Quality Standards

## Code Standards

- All schemas must pass validation
- Python code follows PEP 8
- Type hints required for all public APIs
- Unit tests for transformations

## Documentation Standards

- Every concept must have:
  - Clear definition
  - Usage example
  - Relationship to other concepts
- Changes must update relevant docs

## Semantic Standards

- Prefer specific over generic names
- Use industry-standard terminology where it exists
- Document any ambiguous terms in glossary
- Maintain consistent naming patterns

# Extension Mechanism

## Official Extensions

For domain-specific needs that don't belong in core:

```python
# Example: California-specific extension
class CaliforniaExtension(BaseModel):
    """California-specific regulatory fields"""
    cpuc_docket: Optional[str]
    rule_21_status: Optional[str]
    sgip_eligible: bool = False
```

## Custom Extensions

Organizations can create their own extensions:

```python
class MyCompanyExtension(BaseModel):
    """Company-specific fields"""
    internal_id: str
    custom_metadata: Dict[str, Any]
```

# Version Management

## Semantic Versioning

- **Major**: Breaking changes to core schemas
- **Minor**: New features, backwards compatible
- **Patch**: Bug fixes, documentation

## Release Schedule

- Quarterly planned releases
- Hotfixes as needed for critical issues
- Release candidates for major changes

## Migration Support

- Breaking changes include migration scripts
- Deprecation warnings for 2 release cycles
- Migration guides with examples

# Conflict Resolution

## Technical Disputes

1. Discussion in pull request
2. Domain maintainer recommendation
3. Core maintainer decision
4. Advisory board appeal (if needed)

## Semantic Disputes

When parties disagree on meaning:

1. Document both interpretations
2. Create separate concepts if needed
3. Let usage patterns determine preference

## Example: "Revenue" Definition

```python
# Different contexts need different definitions
class GrossRevenue(BaseModel):
    """Total revenue before any deductions"""
    amount: float

class NetRevenue(BaseModel):
    """Revenue after specific deductions"""
    amount: float
    deductions: List[str]
```

# Community Engagement

## Communication Channels

- GitHub Issues: Feature requests, bug reports
- GitHub Discussions: General questions, ideas
- Mailing List: Major announcements
- Quarterly Video Calls: Roadmap planning

## Recognition

- Contributors list in README
- Author attribution in commits
- Special recognition for significant contributions

# Implementation Timeline

## Phase 1: Foundation (Months 1-3)

- Establish core schemas
- Basic governance processes
- Initial maintainer team

## Phase 2: Growth (Months 4-6)

- First external contributions
- Domain maintainer recruitment
- Advisory board formation

## Phase 3: Maturity (Months 7-12)

- Stable release process
- Extension ecosystem
- Policy integration pilots

# Success Metrics

## Adoption

- Number of organizations using ontology
- Data volume processed
- API implementations

## Community Health

- Pull request response time
- Issue resolution rate
- Contributor diversity

## Technical Quality

- Test coverage
- Documentation completeness
- Breaking change frequency
