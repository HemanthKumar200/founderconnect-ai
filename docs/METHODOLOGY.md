# 1. Approach

FounderConnect AI was interpreted as a complete assignment-focused product with a profile workflow, startup discovery, transparent founder ranking, evidence-based email drafting, safe test sending and outreach tracking. The implementation prioritises working end-to-end features over browser AI or large datasets.

# 2. Data sourcing

The seed dataset contains ten Indian startups and ten founders: Razorpay, BrowserStack, Postman, Whatfix, Darwinbox, Qure.ai, Niramai, Haptik, Sarvam AI and Skyroot Aerospace. Names and company descriptions were checked against each company's official About or Company page. Public professional profile URLs are included where a stable public LinkedIn URL could be used. No personal email addresses are invented or published.

# 3. Email-finding method

The product displays `Unknown` unless a professional email is explicitly sourced. A production workflow would start with official company press pages and contact pages, then compare public naming patterns only as unverified candidates. Syntax validation and DNS MX checks establish only domain validity, not mailbox existence. Public-source confirmation is required for a status of Publicly listed. SMTP mailbox probing and bulk unsolicited sending are intentionally not implemented.

For 1,000 founders, free manual research may require 8-15 minutes per confirmed source or 133-250 person-hours. Public directory exports or commercial discovery tools can reduce this to approximately 20-40 person-hours for candidate collection. A sample fully loaded cost estimate is 200 hours x illustrative $15/hour = $3,000, plus optional $0.01-$0.10 per discovered record and $0.01-$0.05 per verification. Any commercial prices should be rechecked and dated before use.

# 4. Matching and personalisation

Recommendations calculate scores dynamically. The transparent heuristic uses skill overlap 40%, industry interest 25%, preferred role 20%, experience/project terms 10%, and preferred location 5%. Matching skills and explanations are derived from the profile and startup text. Scores are relevance indicators, not hiring probabilities.

Email generation uses the candidate's supplied name, skills, projects, experience, preferred role and the startup's verified description and industry. It does not claim achievements, relationships or hiring opportunities that are not in the supplied evidence.

# 5. Tools and AI used

The application uses deterministic evidence-based text generation, PyMuPDF PDF extraction, and a lightweight text-token matching heuristic. No paid AI API or mandatory model key is used. The AI coding assistant used during implementation was GitHub Copilot through Copilot SDK in VS Code.

# 6. Tech stack and architecture

The frontend is React and Vite with Lucide icons and React Router. The backend is Django REST Framework with SQLite locally and Neon-compatible DATABASE_URL support in production. Vercel configuration provides a Python serverless entry point and static frontend output. Profile and outreach records use browser session ownership for local isolation.

# 7. Costs

Local development has no paid service cost. GitHub hosting and Vercel may use free tiers subject to provider limits. Neon may use a free PostgreSQL tier. No paid AI API is required. SMTP test sending may use a configured personal or developer inbox. Commercial discovery and verification services are optional and are not assumed in this implementation.

# 8. Limitations and trade-offs

Resume extraction is evidence-based but not a full NLP parser. PDF layout can affect extraction quality. The seed dataset is intentionally smaller than 20-30 records because quality and source clarity were prioritised over invented records. Founder recommendations use a transparent lexical heuristic rather than semantic embeddings. Session ownership is suitable for an assignment or local demo, not a complete SaaS tenant system. DNS and mailbox verification require additional production integrations.

# 9. Beyond the product

Future enhancements include semantic search, opt-in founder talent discovery, human-reviewed outreach, reply classification, follow-up reminders, email quality scoring, duplicate outreach prevention, consent and suppression lists, data freshness monitoring and a multi-tenant SaaS architecture.
