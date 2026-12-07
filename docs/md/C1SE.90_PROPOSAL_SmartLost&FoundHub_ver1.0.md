<!-- Nguồn: C1SE.90_PROPOSAL_SmartLost&FoundHub_ver1.0.docx -->

International School

Capstone Project 1

CMU-IS 450

C1SE.90

Project Proposal

Version 1.0

Date: August 27th, 2026

Smart Lost & Found Hub - Smart Web System for Finding and Matching Lost Items

Submitted by:

Vu, Tran Van

Nam, Trinh Hoai

Bao, Truong Duc Gia

Hoang, Vo Duy

Nhung, Vo Thi Hong

Approved by

ThS. Nhat, Nguyen Minh

Proposal Review Panel Representative:

Name				Signature			Date

Capstone Project 1 - Mentor:

Name ThS. Nhat, Nguyen Minh	Signature			Date

DOCUMENT NAME

REVISION HISTORY

1. Project Title

Smart Lost & Found Hub - Smart Web System for Finding and Matching Lost

Items.

2. Team Members

Table 1: Team’s Information Organization

3. Supervisor(s)

Full name: Nguyen Minh Nhat

Email: nhatnm2010@gmail.com

Tel: 0905125143

Department: Department of Science and Technology

4. Problem Statement

Almost every day while scrolling through social media groups, we come across posts about lost documents, wallets, or other personal belongings. It's clear that the demand for finding lost items and the community's desire to return them is huge. However, relying entirely on platforms like Facebook or Zalo is currently causing too many problems. The most obvious issue is how fast information gets buried. A post about a lost or found item easily sinks under dozens of entertainment posts just a few hours later. Since there are no dedicated search tools, filtering through this information has to be done completely manually, making the chances of the loser and the finder actually connecting extremely slim.

But the most concerning issue lies in security loopholes. When a kind-hearted person finds an item and posts an unredacted photo of an ID card or driver's license online to find the owner, they inadvertently create an opening for bad actors. There have been numerous cases where scammers use those exact public images to falsely claim the items, or even call to extort the person who lost them. Even more dangerously, this sensitive personal information can easily be stolen to take out black-market loans or commit other types of fraud. Good intentions, without the right tools, can unintentionally push the person who lost their belongings into even bigger trouble.

Observing these real-world shortcomings, our team realized the need for a specialized technological solution to replace the current ad-hoc methods, which is exactly why the Smart Lost & Found Hub project was born. Our goal goes beyond just building a basic posting website; we aim to create a smart system capable of genuinely protecting its users. By integrating AI and image processing technology (OCR), the system will automatically read and blur sensitive information on documents the moment they are uploaded, while also automatically cross-referencing data to accurately match the item with its rightful owner. This project not only allows our team to practically apply modern technologies like Modular Monolith and OWASP security standards, but it also strives to build a civilized, safe platform to connect the community.

5. Survey / Existing Solutions

Table 2: Comparative Analysis

6. Objectives and Scope

6.1. Objectives

The objectives of this project are defined based on the SMART criteria:

Specific: The primary objective is to build a secure web platform that acts as a trusted intermediary connecting finders and losers of personal assets. The system will integrate Google Cloud Vision API for OCR and automatic redaction of sensitive data (Auto-masking), and implement a Smart Matching Engine utilizing Vector Embeddings on Supabase (pgvector) to proactively pair lost and found reports.

Measurable: The project commits to specific performance metrics:

Achieve OCR text extraction and image redaction in under 3 seconds per image.

Execute the similarity matching algorithm in under 2 seconds per background run.

Automatically trigger proactive notifications when the matching similarity score reaches 75% or higher.

Achievable: The scope is highly feasible and optimally distributed for a 5-member software engineering team. The project utilizes a practical Modular Monolith architecture (ReactJS, FastAPI, Supabase) and will be executed following strict Agile/Scrum methodologies.

Relevant: This solution directly addresses the urgent community pain point of lost personal belongings and identity documents. It actively mitigates the risk of identity theft for black-market credit borrowing and fosters a civilized culture of returning lost items securely.

Time-bound: The entire lifecycle-including analysis, design, development, testing, and Final Release of the Minimum Viable Product (MVP)-is strictly scheduled to be completed within a 3-month timeframe (4 Sprints).

6.2. Scope

In Scope (System Features & Business Logic):

User & Authentication Management: Secure multi-method registration and login; user profile management; and tracking of personal reporting history.

Multi-step Reporting Workflow (Wizard Form): Standardized, intuitive forms for submitting 'Lost Reports' and 'Found Reports', including support for multiple image uploads and basic location tagging.

AI Ingestion & Auto-masking Pipeline: Integration with Google Cloud Vision API to automatically extract text (OCR) from uploaded images and proactively redact (auto-mask) sensitive personal data (e.g., ID card numbers, addresses) before making the post public.

Smart Matching Engine: An automated matching system powered by Supabase and pgvector. The system will convert item descriptions and image data into vector embeddings to execute high-performance similarity searches, efficiently pairing lost and found items.

Proactive Notification System: Automated web push and email alerts triggered immediately when the system detects a potential match with a similarity score exceeding a defined threshold (e.g., 75%).

Anti-Fraud Ownership Verification: A multi-layered security mechanism requiring users to pass a "Blind Question" or "Masked Info Challenge" to prove ownership before the system unlocks secure communication channels for item handover.

Admin Portal: A centralized dashboard for administrators to monitor real-time system metrics, manually moderate high-value or sensitive item reports, handle user disputes, and manage account suspensions.

Out of Scope (Features Deferred for Future Phases):

# Native Mobile Applications: The current phase focuses strictly on delivering a highly optimized, Responsive Web Application. Native iOS (Swift/Flutter) or Android development is excluded from this 3-month timeline.

# Conversational AI Chatbot: The system will utilize structured wizard forms for data entry rather than implementing a free-text, natural language processing (NLP) chatbot for reporting items.

# National Database Integration: Due to strict legal and security constraints, the system will not integrate directly with any National Citizen Databases or official Police API endpoints.

# Complex Geofencing & Spatial Algorithms: Advanced geospatial querying (e.g., utilizing PostGIS for dynamic radius matching) is excluded to streamline database operations. Location matching will be handled through standardized metadata and text correlation.

# Blockchain-based Verification: The system relies on secure, traditional relational database audit trails rather than implementing Smart Contracts or Blockchain technology for transaction logging.

7. Key Features & Requirements

7.1. Key Features (Main Functions)

## The Smart Lost & Found Hub system provides 8 core functional modules specifically designed for the Web platform:

## Smart Report Wizard: A web interface supporting a standardized, step-by-step reporting process. It allows users to categorize items (Documents, Electronics, Wallets, Vehicles, Others), attach timestamps, and visually pinpoint locations on a Leaflet.js digital map.

## AI Ingestion & Auto-masking: Utilizes Google Cloud Vision API to automatically recognize text (OCR) on ID cards, student cards, and driver's licenses, while performing Label Detection to classify items. The system automatically masks sensitive fields (e.g., the last 6 digits of an ID card, detailed addresses) on public images to protect personal data in compliance with Decree 13/2023/ND-CP.

## Multi-layered Matching Engine: An algorithm that calculates multi-dimensional similarity scores: exact entity matching (Entity Match 95-100%), semantic description & feature vector matching (Cosine Similarity via pgvector on Supabase), and relative location data matching within a valid timeframe.

## Proactive Alerts: As soon as the matching algorithm detects a similarity score exceeding the threshold (>= 75%), the system automatically pushes real-time alerts via Web Push Notifications and sends an Email with a direct verification link to the rightful owner.

## Anti-Fraud Challenge: Eliminates impersonation fraud through a 2-layer challenge: (1) Answering a Blind Question set by the finder; (2) Accurately entering the characters/digits that were masked on the document (Masked Info Challenge). Only users who answer correctly can unlock the communication channel.

## Secure Internal Chat & Safe Handover Map: Allows both parties to communicate directly via an anonymous internal chat system to schedule a handover location, preventing the premature exposure of personal phone numbers.

## Reputation Scoring: The system adds or deducts reputation points based on post-handover feedback, challenge response history, and account verification levels. It automatically restricts privileges for accounts exhibiting fraudulent behavior.

## Admin Dashboard: An intuitive interface allowing administrators to moderate posts, manually approve high-value item reports, trace Audit Logs, and handle dispute resolutions.

7.2. Requirements

Functional Requirements (FR):

FR01 - Account & Authentication Management: The system must allow users to register and log in via Email/Password and Google OAuth2, with OTP verification sent via Email/SMS.

FR02 - Create Lost Report: The system must allow users to create detailed lost reports including: item category, title, identifying description, time of loss, GPS location on the map, image uploads, and the configuration of a hidden security question (Blind Question).

FR03 - Create Found Report: The system must provide an interface to upload images of found items, automatically route images through the AI Pipeline for OCR extraction and item classification, and require the finder to confirm the auto-redacted content.

FR04 - AI Extraction & Auto-masking: The system must automatically recognize information fields on documents using Google Cloud Vision API and apply an Auto-blur mask to sensitive information (card numbers, addresses) on public images.

FR05 - Multi-criteria Matching Algorithm: The system must automatically execute a background matching algorithm (Background Job) to calculate similarity scores between lost and found reports based on Entity Hash, Semantic Embedding (Vector), and relative location data.

FR06 - Automated Push Notifications: The system must automatically send Emails and Web Push Notifications to the owner when a found report reaches a similarity score of >= 75%.

FR07 - Ownership Verification Challenge: The system must require the claimant to pass the Blind Question and Masked Info Challenge. A maximum of 3 incorrect attempts is allowed before temporarily locking the claiming privilege.

FR08 - Unlock Contact & Internal Chat: The system must only unlock the anonymous chat channel or display contact info when the claimant successfully verifies ownership.

FR09 - Close Report & Reputation Rating: The system must allow users to close reports upon successful item recovery and rate the other party's Reputation Score.

FR10 - Moderation & Administration: The system must provide an Admin interface to moderate posts, manually approve high-value items, ban violating accounts, and export statistical reports.

FR11 - Safe Handover Point Location: The system must integrate a Leaflet map displaying safe handover points (e.g., Police stations, student management offices) in the vicinity of both parties.

Non-Functional Requirements (NFR):

# NFR01 - Performance: Page load and API response times must be under 1.5 seconds. AI OCR/Labeling processing and Vector Embedding generation must take less than 3 seconds per image. The Matching Engine processing must complete in under 2 seconds.

# NFR02 - Security & Privacy: Strict compliance with Decree 13/2023/ND-CP. Original images containing sensitive data must be stored in Supabase's Private Storage and accessed only via time-limited Signed URLs. Passwords must be hashed using Argon2/Bcrypt. OWASP web security standards must be applied.

# NFR03 - Usability & Responsiveness: The Web interface must be 100% optimized for both Desktop and Mobile Web using ReactJS/Tailwind CSS. The report creation process must be streamlined, completing in a maximum of 3-4 clear steps.

# NFR04 - Reliability & Availability: The system must maintain an Uptime of at least 98% throughout the testing phase. The matching algorithm and AI pipeline must be orchestrated asynchronously so as not to block user workflows.

# NFR05 - Scalability & Architecture: The system architecture must follow a Modular Monolith model, utilizing Python (FastAPI) as the core backend for business logic and AI, combined with Supabase (PostgreSQL & pgvector) to optimize performance and simplify maintenance within the 3-month project timeframe.

8. Constraints and Assumptions

## Table 3: Constraints and Assumptions

9. Target Users / Stakeholders

Primary Users

People who lose items: Individuals looking to quickly report lost belongings. They need a system that can proactively scan for matches using AI, rather than forcing them to scroll through hundreds of posts manually, while ensuring their lost ID cards are not exploited by scammers.

People who find items: Individuals who find lost belongings and want to report them effortlessly. By utilizing the system's AI OCR, they can upload images without the fear of legal liability for accidentally exposing someone else's sensitive information (thanks to Auto-masking).

Students and Young Users: A highly mobile demographic frequently carrying valuables (phones, wallets, laptops, ID cards) on campuses or in public spaces, needing a fast, mobile-responsive Web platform to resolve lost-and-found situations securely.

Secondary Users / Stakeholders

System Administrators: Individuals responsible for monitoring real-time system metrics, manually approving high-value item reports, resolving user disputes (e.g., failed ownership verification), and managing account reputations.

Safe Handover Partners (Security Personnel / Staff): University student affairs staff, building management, or local police who act as safe, physical exchange points for high-value or sensitive items, ensuring physical safety during the handover.

Benefits for primary users:

# Reduced Legal Liability: Organizations deploying this system are shielded from data privacy violations regarding public ID exposure, thanks to the automated AI redaction pipeline.

# Operational Efficiency: Administrators can efficiently manage and moderate reports through a centralized dashboard with automated spam and fraud detection.

# Community Trust: Fosters a secure, transparent, and civilized culture of returning lost items within campuses and residential communities.

10. Technology Stack

Frontend & Client-Side:

React.js & Tailwind CSS: Used to build a dynamic, highly responsive, and mobile-friendly web interface for users and administrators.

Axios / Fetch API: Facilitates seamless, asynchronous communication between the client interface and the backend RESTful APIs.

Backend & Database:

Python (FastAPI): Serves as the core backend framework to handle high-speed RESTful APIs, complex business logic, and native integration with AI data pipelines (replacing Node.js).

Supabase (PostgreSQL with pgvector): Acts as a unified database to securely store highly structured relational data (users, reports) alongside high-dimensional vector embeddings for the similarity search engine (replacing MongoDB).

Authentication & Authorization: Utilizes robust JWT-based authentication (managed natively via Supabase Auth) for secure, role-based access control (User vs. Admin).

AI Services & Storage:

Google Cloud Vision API: Automatically processes uploaded images for Optical Character Recognition (OCR), Label Detection, and executes the Auto-masking pipeline for sensitive ID redaction.

Semantic Vector Matching Engine: Converts item descriptions and image metadata into vector embeddings, utilizing pgvector to calculate exact Cosine Similarity scores for automated matching.

Supabase Private Storage: Ensures legal compliance by storing unmasked, sensitive images in isolated cloud buckets, accessible only via time-limited Signed URLs (replacing Cloudinary).

# Architecture & Development Tools:

Modular Monolith Architecture: Organizes code into independent domain modules (Auth, Matching, Reports) within a single deployable application to balance clean architecture with rapid deployment speed.

Project Management & Testing: Utilizes GitHub for version control, Postman for API endpoint testing, and Jira for Agile/Scrum task tracking.

Docker: Containerizes the FastAPI backend and AI processing pipelines to ensure complete consistency across development, testing, and production environments.

11. Methodology & Development Plan

Our project management approach involves utilizing the SCRUM framework, known for flexibility and iterative development. This allows us to break the project into manageable sprints, focusing on specific features and adapting to stakeholders' needs.

## 11.1. Scrum Process

## Figure 1: General SCRUM Process

Scrum is an iterative and incremental agile software development framework for managing software projects and product or application development.

Scrum focuses on project management institutions where it takes time to plan.

Mechanisms of empirical process control, where feedback loops that constitute the core management technique are used as opposed to traditional command-and-control management.

Its approach to planning and managing projects is by bringing decision-making authority to the level of operation properties and certainties.

The system is built on a Modular Monolith architecture for efficient development, utilizing the following stack:

Frontend: ReactJS and Tailwind CSS for a modern, responsive user interface.

Backend: Python (FastAPI) to deliver high-performance processing and seamless AI integration.

Database: Supabase (PostgreSQL with pgvector) to centrally store structured data and vector embeddings for similarity search.

AI Integration: Google Cloud Vision API for OCR and automatic redaction of sensitive information, paired with Vector Embeddings to accurately match lost and found items.

## To deliver a high-quality solution, we prioritize adaptability, transparency, and collaboration. We actively manage risks through regular evaluations to minimize disruptions. Seamless communication is maintained through Agile practices like daily stand-ups and sprint reviews, supported by project management tools like Jira and GitHub to track progress and ensure timely issue resolution.

11.2. Sprint Plan

## Table 4: Project Schedule

11.3. Budget and Cost Estimate

## Table 5: Cost person/hours

## Table 6: Total cost estimation

## Table 7: Description

Explain:

Amount of working hours = 5 members * 3 hours * 99 days

Others cost: 5 people * $100

12. System Architecture Overview

12.1. System Architecture

The system is designed based on a modern Client-Server architecture utilizing the Modular Monolith pattern, adapting the MVC (Model – View – Controller) principles for web platforms. The purpose of this architecture is to clearly separate the user interface, business logic, data management, AI integration, and security into cohesive modules within a unified backend framework. This approach helps the development team maintain clear responsibilities, simplify testing, and significantly reduce deployment complexity within the strict 3-month project timeframe.

The architecture is specifically tailored to support the project's core workflow: a user creates a Lost or Found Report; the system instantly processes uploaded images via Google Cloud Vision API for OCR and Auto-masking; the Matching Engine (utilizing pgvector) compares reports multi-dimensionally; the system notifies potential matches; users complete a strict ownership verification (Blind Challenge); verified users are securely connected for a safe handover; and the report is finally closed and rate.

12.2. System Context

Figure 2: System context diagram

System context description:

User (Finder / Loser)

Into the system:

Register/login (via email, JWT, or OTP)

Manage personal profile and view current reputation score

Create Lost Reports and Found Reports by providing item descriptions, categories, time, and location

Upload item or identification document images for AI processing

Search & filter lost/found reports (by keywords, category, status, and geographic radius)

Submit ownership verification answers (Blind Questions & Masked Information Challenges)

Communicate with connected users via the secure internal messaging channel

Confirm safe exchange completion and close reports

Rate interactions and provide reputation feedback for other users

From System to User:

Display AI-processed search results with Auto-masked images to protect sensitive personal data

Smart Match Alerts: Push notifications for highly similar lost/found reports (powered by pgvector semantic matching)

Display ownership verification results (Pass/Fail alerts and attempt limits)

Unlock secure messaging channels only after successful ownership verification

Safe Exchange Map: Visualize nearby secure handover locations (e.g., campus security desks, management offices) via Leaflet.js

Send real-time report status and exchange progress updates

Admin (System Administrator)

Into the system:

Login to the secure administrative portal

Review verification logs and resolve user disputes (e.g., failed ownership claims)

Moderate reported, inappropriate, or suspicious lost/found content

Manage user accounts, assign roles, and apply account suspensions if necessary

Manage and configure coordinates for Safe Exchange Points on the system map

From System to Admin:

Provide comprehensive dashboards with user, match, and report statistics

Automated alerts on suspicious verification activities (e.g., repeated failed attempts)

Display detailed system, error, and security audit logs

Google Cloud Vision API (AI Service)

Into the system (From AI to System):

Return extracted text data (OCR) from uploaded identification documents

Return processed, redacted images (Auto-masking) to hide sensitive information

Return object detection labels to auto-categorize uploaded items (e.g., wallet, laptop)

From System to AI:

Send raw, uploaded images of found items and documents for immediate AI processing

External Services (Map, Auth, Notification, Cloud Storage)

Into the system (From External to System):

Return geographic coordinates and map rendering data (Map Service)

Return OTP validation and identity verification status (Auth/eKYC Service)

Return secure, short-lived Signed URLs for accessing protected images (Supabase Storage)

From System to External:

Request location data and rendering assets for Safe Exchange Points

Trigger OTP generation and dispatch email/web-push notifications for match alerts

Upload unmasked original images to isolated private storage buckets

13. Potential Risks and Mitigation Strategies

## Table 8: Risk and Mitigation Strategies

14. Expected Outcomes / Deliverables

The project is expected to produce the following deliverables:

Web Application:

A fully functional, responsive Smart Lost & Found Hub web-based system, featuring advanced AI-driven image processing (Google Cloud Vision for OCR and Auto-masking) and semantic vector matching (via pgvector).

Comprehensive User and Admin interfaces equipped with personalized dashboards, secure Blind Question & Masked Information challenges for ownership verification, Leaflet.js map integration for Safe Exchange Points, internal secure messaging, and automated match notifications.

Source Code:

Complete, well-structured, and fully documented source code (React.js Frontend, FastAPI Backend, and AI API Integrations).

Hosted and managed on a version control platform (GitHub).

Technical Documentation:

Architecture Design Document

Database Design Document

User Interface Design Document

Project Process Documentation:

Product Backlog

User Stories

Test Plans

Test Cases

Sprint Backlog

Coding Standards

Meeting Minutes

Reflection

Final Report:

A comprehensive project report detailing the project objectives, methodology, system implementation, testing results, compliance with privacy regulations (Decree 13/2023/NĐ-CP), and recommendations for future improvements.

15. Conclusion

# Concluding this project proposal, the Smart Lost & Found Hub enters its intensive 3-month development phase with the objective of transforming the fragmented and risky nature of traditional lost-and-found groups into a highly secure, privacy-first, AI-driven ecosystem. Within the estimated roadmap, the project commits to resolving critical limitations regarding data privacy and fraudulent claims by integrating the Google Cloud Vision API for automated sensitive data redaction (Auto-masking), deploying a multi-layered Semantic Vector Matching Engine (via pgvector) for proactive item recovery, and ensuring rigorous ownership validation through Blind Question challenges and Safe Exchange Point mapping. Backed by a solid technical foundation—leveraging a Modular Monolith architecture with FastAPI, ReactJS, and Supabase—alongside a proven effective Agile/Scrum process, the Smart Lost & Found Hub promises to eliminate barriers ranging from "the fear of exposing personal information" to "falling victim to impersonation," ultimately becoming a powerful, trustworthy, and socially impactful platform for the community.

16. References

## Table 9: References

17. Attachment

17.1. Brief description of product ideas (less than 7 statements)

## Smart Lost & Found Hub is a responsive web-based platform designed to securely connect individuals who have lost items with those who have found them, utilizing AI to fundamentally streamline the recovery process. The system leverages the Google Cloud Vision API to automatically extract text from uploaded documents and immediately redact sensitive personal data (Auto-masking), ensuring strict compliance with privacy regulations. Instead of relying solely on manual keyword searches, the platform employs a Multi-layered Semantic Vector Matching Engine to proactively analyze item descriptions, visual categories, and geographic data, instantly notifying users of high-probability matches. To effectively combat fraudulent claims and impersonation, the system implements a rigorous ownership verification workflow featuring Blind Questions and Masked Information Challenges before unlocking any secure communication channels. Furthermore, the platform facilitates secure real-world item handovers by integrating interactive maps to visualize nearby Safe Exchange Points, such as campus security desks or management offices. By combining advanced AI image processing, semantic search, strict privacy controls, and physical safety measures, the project aims to foster a trustworthy, efficient, and highly secure community-driven recovery ecosystem.

17.2. Requirements

## Table 10: Requirements

| Document Title | Proposal Document | Proposal Document | Proposal Document |

| --- | --- | --- | --- |

| Author(s) | Vu, Tran Van | Vu, Tran Van | Vu, Tran Van |

| Role | Scrum Master | Scrum Master | Scrum Master |

| Date | Aug 27th, 2026 | File name: | C1SE.90_PROPOSAL_SmartLost&FoundHub_ver1.0.docx |

| Version | Date | Comments | Author |

| --- | --- | --- | --- |

| v1.0 | 27 Aug 2026 | Official | All members |

| Full Name | Phone | Email | Position |

| --- | --- | --- | --- |

| ThS. Nhat, Nguyen Minh | 0905125143 | nhatnm2010@gmail.com | Mentor |

| Vu, Tran Van | 0795782625 | tvanvu25@gmail.com | Scrum Master |

| Nam, Trinh Hoai | 0393759142 | namtrinhhoai20052019@gmail.com | Team Member |

| Bao, Truong Duc Gia | 0985706101 | baotruong14052005@gmail.com | Team Member |

| Hoang, Vo Duy | 0796506825 | hoangvo230705@gmail.com | Team Member |

| Nhung, Vo Thi Hong | 0353360229 | vthnhung1604@gmail.com | Team Member |

| Product / System | How They Solve the Problem | Strengths | Limitations / Differences |

| --- | --- | --- | --- |

| Social Media & Community Groups (Facebook, Zalo, Forums) | Users post lost/found items with images on community groups and student forums. | Massive existing user base. Familiar posting process; information spreads quickly initially. | Limitations: Posts are quickly buried by feed algorithms. High risk of identity exposure (ID cards), easily exploited by scammers for impersonation or extortion. |

| Traditional Lost & Found Offices (Notice Boards) | Found items are gathered at student management offices or building management boards and recorded manually in logbooks. | High reliability and physical security during the handover process. Minimizes the risk of on-the-spot impersonation. | Limitations: Localized scope (no integration between different areas). Owners must visit in person; lacks digital search tools and automatic notifications. |

| Basic Classified Websites (Legacy Systems) | Provides manual forms to post lost/found items. Supports basic search using static filters and keywords. | Data is consolidated into a centralized channel. Information is retained longer compared to social media. | Limitations: Users must manually input all data (prone to errors). No redaction for sensitive information. Purely keyword-based search; unable to process images. |

| Smart Lost & Found Hub (Proposed System) | A smart Web platform (Modular Monolith) integrating AI for automated data extraction, similarity search (Vector DB), and hidden verification. | Fully automated from image recognition to matching. Privacy protection aligned with OWASP standards and current data privacy laws. | Core Differences: - Auto-masking: Utilizes Google Cloud Vision API for instant OCR and redaction of sensitive info. - Smart Matching: Intelligent similarity search powered by pgvector on Supabase. - Anti-Fraud: Requires answering a Blind Challenge to prevent false claims and impersonation. |

| Constraint | Constraints Description | Guidelines for Acceptance |

| --- | --- | --- |

| Economic | Academic, non-profit capstone project with a zero-budget constraint, requiring modern AI and cloud storage integration without incurring high API costs. | Optimize hosting and operational costs by strictly utilizing free-tier cloud services (Vercel, Render, Supabase). Leverage Google Cloud Vision API's free tier instead of hosting resource-heavy custom open-source models. |

| Environmental & Technical | The system requires efficient AI processing (OCR, Auto-masking) and high-performance vector similarity matching within a tight 3-month development window. | Avoid over-engineering. Implement a streamlined Modular Monolith architecture using Python (FastAPI) and utilize Supabase (pgvector) to handle both relational data and spatial/vector queries efficiently in a single database. |

| Ethical & Legal | The system handles highly sensitive personal identification documents (ID cards, driver's licenses), posing severe legal risks if data is leaked. | Strictly comply with Decree 13/2023/ND-CP. Implement mandatory Auto-masking before any image goes public. Store original images in Private Storage accessed solely via short-lived Signed URLs. |

| Public Health, Safety & Fraud Prevention | High risk of malicious actors exploiting found item posts to extort money, demand ransoms, or falsely claim valuable assets. | Deploy a strict two-layer defense mechanism: Blind Questions and Masked Info Challenges. Implement rate limiting (max 3 failed attempts) and mandate Admin approval for exceptionally valuable items. |

| Social  and  Global | Designed for individuals and groups, with potential global expansion and community-driven content. | Enable role-based sharing, regional customization of menus, and scalable multilingual support. |

| Cultural & Localization | Focuses directly on Vietnamese users, requiring accurate extraction of localized ID formats and addressing local community behaviors. | Utilize AI models proven to have high accuracy with Vietnamese diacritics and administrative fonts. Promote a civilized local culture through a gamified Reputation Scoring system. |

| Sustainability & Maintainability | The system must be maintainable, stable, and easily hand-overable to future development teams without breaking the core architecture. | Ensure sustainable development practices by containerizing the application (Docker), establishing CI/CD pipelines (GitHub Actions), and generating standardized API documentation (Swagger/OpenAPI). |

| No | Task Name | Duration  (Day) | Start Date | End Date |

| --- | --- | --- | --- | --- |

| 1 | Initial | 7 | 26/08/2026 | 01/09/2026 |

| 1.1 | Gathering Requirement | 4 | 26/08/2026 | 29/08/2026 |

| 1.2 | Create Proposal Document | 3 | 30/08/2026 | 01/09/2026 |

| 2 | Start Up | 4 | 02/09/2026 | 05/09/2026 |

| 2.1 | Project Kick-off Meeting | 1 | 02/09/2026 | 02/09/2026 |

| 2.2 | Create Document | 3 | 03/09/2026 | 05/09/2026 |

| 3 | Development | 84 | 06/09/2026 | 28/11/2026 |

| 3.1 | Sprint 1 | 21 | 06/09/2026 | 26/09/2026 |

| 3.2 | Sprint 2 | 21 | 27/09/2026 | 17/10/2026 |

| 3.3 | Sprint 3 | 21 | 18/10/2026 | 07/11/2026 |

| 3.4 | Sprint 4 | 21 | 08/11/2026 | 28/11/2026 |

| 4 | Project’s Retrospective Meeting | 1 | 29/11/2026 | 29/11/2026 |

| 5 | Final Release | 3 | 30/11/2026 | 02/12/2026 |

|  | Total | 99 | 26/08/2026 | 02/12/2026 |

| Full Name | Role | Salary Rate (USD/hour) |

| --- | --- | --- |

| Vu, Tran Van | Scrum Master | 2 |

| Nam, Trinh Hoai | Team Member | 2 |

| Bao, Truong Duc Gia | Team Member | 2 |

| Hoang, Vo Duy | Team Member | 2 |

| No | Criteria | Price (USD) | Total (USD) |

| --- | --- | --- | --- |

| 1 | Working hour | $2/hour | $2970 |

| 2 | Other costs | $100 | $500 |

|  |  |  | $3470 |

| Description | Amount | Unit |

| --- | --- | --- |

| Number of members | 5 | Person |

| Number of working hours per day | 3 | Hour |

| The cost of working per hour per person | 2 | USD |

| The duration of the project | 3 | Month |

| The number of working days | 99 | Day |

| No | Risks Details | Percent | Impact (1-5) | Exposure | Mitigation Strategies |

| --- | --- | --- | --- | --- | --- |

| 1 | Low User Adoption (Cold Start Problem): The system relies heavily on a large community. A lack of initial active users and missing item records will make the platform useless. | 40% | 5 | 2.0 | Conduct campus/community awareness campaigns; Collaborate with local facilities (e.g., student affairs, security guards) to digitalize their existing physical lost & found inventory. |

| 2 | Fraudulent or False Claims: Malicious users may attempt to claim valuable items (phones, wallets) that do not actually belong to them. | 35% | 4 | 1.4 | Implement a strict verification process (e.g., requiring claimants to describe hidden details, provide passwords, or show purchase receipts); Add a reporting feature for suspicious users. |

| 3 | Data Privacy and Security Risks: Leakage of sensitive user information such as phone numbers, real-time locations, and home addresses. | 25% | 5 | 1.25 | Mask direct contact information (use in-app chat instead of displaying phone numbers); Encrypt sensitive database fields; Only share location data when both parties agree. |

| 4 | Technical Complexity (Matching & Location): The team may face difficulties implementing Map APIs (Leaflet.js / Map APIs) real-time notifications, or advanced search algorithms for item matching. | 30% | 4 | 1.2 | Allocate time for researching Map APIs and notification services (e.g., Firebase); Consult the group's advisor,  ThS. Nguyen Minh Nhat; Start with basic keyword search before implementing complex matching. |

| 5 | Low-Quality Data & Spam: Users posting blurry images, vague descriptions (e.g., "lost a key"), or irrelevant content, making the search engine ineffective. | 40% | 3 | 1.2 | Require mandatory fields for item submissions (category, color, specific location, date); Provide dropdown menus for categories instead of free text; Implement basic image size/quality requirements. |

| 6 | Project Schedule Delays: Team members have conflicting study/work commitments, leading to missed deadlines for coding and documentation. | 50% | 3 | 1.5 | Create buffer times in the project timeline; Use Agile methods (Daily Scrums) and tools like Jira/Trello to track progress; Prioritize developing core features (posting and searching) first. |

| No. | References | Document Information |

| --- | --- | --- |

| 1 | Scrum Model | https://en.wikipedia.org/wiki/Scrum_(software_development) |

| 1 | Scrum Model | https://www.atlassian.com/agile/scrum |

| 1 | Scrum Model | https://www.digite.com/agile/scrum-methodology/ |

| 1 | Scrum Model | https://www.scrum.org/resources/scrum-guide |

| 1 | Scrum Model | https://learn.microsoft.com/en-us/azure/devops/boards/sprints/best-practices-scrum?view=azure-devops |

| 2 | Technical | https://react.dev/learn (React.js Frontend) |

| 2 | Technical | https://fastapi.tiangolo.com/ (Python FastAPI Backend) |

| 2 | Technical | https://supabase.com/docs (Supabase Database & Auth) |

| 2 | Technical | https://github.com/pgvector/pgvector  (pgvector for Semantic Search) |

| 2 | Technical | https://cloud.google.com/vision/docs  (Google Cloud Vision API) |

| 2 | Technical | https://leafletjs.com/reference.html (Leaflet Maps) |

| 3 | Standard | https://standards.ieee.org/standard/29148-2018.html (Systems and software engineering — Life cycle processes) |

| 3 | Standard | https://standards.ieee.org/standard/12208-2017.html |

| 3 | Standard | https://en.wikipedia.org/wiki/Scrum_(software_development) |

| 3 | Standard | https://owasp.org/Top10/  (OWASP Top 10 Web Application Security Risks) |

| 4 | Legal & Domain (Others) | https://thuvienphapluat.vn/van-ban/Quyen-dan-su/Nghi-dinh-13-2023-ND-CP-bao-ve-du-lieu-ca-nhan-552666.aspx (Nghị định 13/2023/NĐ-CP về Bảo vệ Dữ liệu Cá nhân) |

| 4 | Legal & Domain (Others) | https://thuvienphapluat.vn/van-ban/Trach-nhiem-hinh-su/Bo-luat-hinh-su-2015-296661.aspx (Điều 288, Bộ luật Hình sự về tội đưa hoặc sử dụng trái phép thông tin mạng máy tính, mạng viễn thông) |

| High-level functional requirements | 1. Automated OCR & Sensitive Data Auto-masking (via Google Cloud Vision). |

| --- | --- |

| High-level functional requirements | 2. Smart Report Creation & Management (Lost and Found items). |

| High-level functional requirements | 3. Semantic Vector Matching & Automated Notifications (via pgvector). |

| High-level functional requirements | 4. Secure Ownership Verification (Blind Questions & Masked Info Challenges). |

| High-level functional requirements | 5. Safe Exchange Point Mapping & Secure Internal Messaging. |

| Quality property requirements (e.g., related to issues: Easy Easy to Use, Easy to Like, Easy to Learn, Easy to Understand, Easy to Buy,...) | 1. Easy to use |

| Quality property requirements (e.g., related to issues: Easy Easy to Use, Easy to Like, Easy to Learn, Easy to Understand, Easy to Buy,...) | 2. Easy to learn |

| Quality property requirements (e.g., related to issues: Easy Easy to Use, Easy to Like, Easy to Learn, Easy to Understand, Easy to Buy,...) | 3. Easy to interact |

| Quality property requirements (e.g., related to issues: Easy Easy to Use, Easy to Like, Easy to Learn, Easy to Understand, Easy to Buy,...) | 4. Easy to understand |

| Quality property requirements (e.g., related to issues: Easy Easy to Use, Easy to Like, Easy to Learn, Easy to Understand, Easy to Buy,...) | 5. Easy to statistics |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 1. Speed & Performance: Page response time below 1.5 seconds; AI OCR and embedding processing completed within 3 seconds per image. |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 2. Accuracy: High-precision semantic matching and accurate sensitive field detection to ensure zero privacy leaks. |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 3. Stability: Reliable operation utilizing a containerized environment (Docker) and fully managed database services (Supabase). |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 4. Safety & Privacy: Strict Auto-masking of identification documents to comply with Decree 13/2023/NĐ-CP, protecting users from impersonation and fraud. |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 5. Scalability: Modular Monolith architecture (FastAPI) allows for rapid deployment now and seamless independent scaling in the future. |

| Operational requirements (related to the following issues: Speed, Accuracy, Performance, Stability, Load Protection, Scalability, Safety,...) | 6. Security: Data protection via HTTPS, robust JWT authentication, Argon2/Bcrypt password hashing, and Private Storage with time-limited Signed URLs. |

| Environmental and operational requirements | 1. Fully accessible via modern web browsers (Chrome, Safari, Edge) across desktop, tablet, and mobile devices (Responsive Web Design). |

| Environmental and operational requirements | 2. Seamless integration with external API services (Google Cloud Vision, Map providers). |
