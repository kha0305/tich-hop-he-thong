<!-- Nguồn: Proposal_C2SE.10_KL_v1.0.docx -->

PROJECT INFORMATION

DOCUMENT APPROVALS

The following signatures are required for approval of this document.

REVISION HISTORY

List of Table

Table 1: Market Research (Feature Comparison) ........................................................... 3

Table 2: Functional Requirements .................................................................................. 6

Table 3: Quality Attributes .............................................................................................. 7

Table 4: Description of Constraints ................................................................................ 8

Table 5: Assumptions of the System ............................................................................. 10

Table 6: User Group Description .................................................................................. 11

Table 7: Development Plan ........................................................................................... 14

Table 8: Risk Management Strategies ...........................................................................18

Table 9: Project Deliverables and Descriptions ............................................................ 21

Table 10: References .....................................................................................................22

List of Figure

Figure 1: Scrum Process ................................................................................................13

Figure 2: System Context Diagram ...............................................................................15

# 1. Project Title

- KinderLog - Preschool daily journal & reporting system with multimodal AI

Integration

# 2. Team Members

# 3. Supervisors

# 4. Problem Statement

Early childhood education is a specialized sector that demands continuous, close monitoring of children physical well-being, daily activities, learning progress, and emotional states. However, in most contemporary preschools, daily activity logging and home-school communication suffer from five critical pain points:

Teacher Overload & Administrative Burden:  Teachers spend between 60 to 120 minutes daily manually recalling and recording journals for 15 to 25 children. This imposes a heavy administrative burden, increases workplace burnout, and drastically reduces time available for direct child care and interaction.

Fragmented & Inconsistent Information:  Handwritten journals or fragmented communications across informal chat groups (e.g., Zalo, Facebook) lack standardized expressions, frequently omit vital health symptoms or behavioral details, and make historical retrieval extremely difficult.

High Information Latency: Parents usually have to wait until the end of the day to receive summary updates about their children, leading to anxiety, lack of reassurance, and weakened two-way engagement with the school.

Lake of Centralized Muti-Tenant Management: School Principals lack centralized quantitative dashboards to monitor completion rates, attendance, and health alerts. Furthermore, System Administrators lack multi-tenant management tools to manage multiple independent school branches efficiently.

High Demand for Visual Classroom Supervision:  While parents strongly desire direct visual observation of classroom activities via camera feeds, deploying physical IP camera infrastructure across classrooms is prohibitively expensive and technically complex, requiring a flexible, secure, and permission-controlled streaming solution.

Impacts of the problem:

For Teachers: Teachers suffer from severe burnout due to excessive paperwork outside teaching hours.

For Parents: Experience prolonged anxiety and diminished trust in childcare quality due to delayed updates.

For School Management: Lack structured digital data needed to streamline administrative workflows and elevate educational services.

Rationale for project selection:

The team selected this domain to leverage Multimodal AI technologies (Whisper ASR combined with Large Language Models) to automate Vietnamese natural speech logging, reducing journal preparation time by over 85%. Additionally, providing a permission-controlled simulated camera streaming module alongside quantitative management dashboards empowers preschools to achieve comprehensive digital transformation.

# 5. Survey / Existing Solutions

### Table 1: Market Research (Feature Comparison)

Gap Analysis & Competitive Advantage:

Superior AI Automation: While existing software forces teachers to manually click through dozens of form fields for 20-30 students, KinderLog combines Voice-to-JSON with a Bulk Logging & Exception Engine. Teachers set default class activity status in one click and only override exceptions for 2-3 specific children, reducing journal creation time from 90 minutes to under 10 minutes per class.

Integrated Camera Supervision: KinderLog introduces a real-time simulated HLS video streaming module protected by Role-Based Access Control (RBAC). Parents can view classroom live-feed simulations during scheduled hours without requiring expensive physical camera integration.

Robust Multi-Tenant Architecture: Clean architectural decoupling between System Super Admin (managing school tenants, licensing, system parameters) and School Principals (managing internal school classes, staff, students, and quantitative analytics).

# 6. 	Objectives and Scope

## 6.1. 	Objectives ( Smart framewwork)

S - Specific: Develop a fully functional web platform (PDJRS / KinderLog) integrated with multimodal AI and a simulated camera supervision system, supporting 4 user roles (System Admin, Principal, Teacher, Parent).

M - Measurable: Reduce daily journal logging time from 90 minutes to under 10 minutes per class (>85% reduction). Achieve >92% Vietnamese Speech-to-Text accuracy (Whisper) and >90% JSON Schema extraction accuracy (LLM). Maintain API response latency <500ms.

A - Achievable: Complete an end-to-end system comprising 8 relational database tables, 10 core use cases, and responsive Web/Mobile UIs within 3 months (12 weeks) following a 3-Sprint Agile/Scrum framework.

R - Relevant: Directly alleviate administrative burdens in preschools, enhance institutional management, and foster parent trust and engagement.

T - Time-bound: Deploy the complete system onto cloud infrastructure (Vercel/Render/AWS) ready for demonstration and capstone defense evaluation.

## 6.2. Scope

In-Scope Features & Requirements:

In-scope:

System Admin Portal: School tenant management, Principal account creation, system configuration, and cloud resource monitoring.

Principal Portal: Internal school management (Classes, Teachers, Students, Parents), quantitative executive dashboard (completion rates, attendance, nutrition, health alerts), and PDF/Excel report export.

Teacher Portal: Student attendance tracking, Vietnamese voice-to-text logging (Voice-to-JSON), Bulk Logging & Exception Engine, photo attachments, and journal review & publishing.

Parent Portal: Daily activity timeline viewing, 'Read' receipt acknowledgment, note feedback, and access to classroom simulated camera stream (HLS/Video player) during allowed schedules.

Multimodal AI Processing Core: Speech-to-Text pipeline (Whisper ASR) integrated with Large Language Models (Gemini Flash / GPT-4o-mini) to extract unstructured audio into structured JSON Schema.

Out-of-scope:

No Automated Medical Diagnosis: The system flags health/nutrition anomalies based on standard thresholds but does not offer automated medical diagnoses.

Single-Language Processing: Voice-to-Text processing is strictly optimized for Vietnamese speech.

No Physical IP Camera Hardware Integration: Direct integration with physical RTSP IP Camera hardware is excluded; simulated video streaming (HLS/Video Loop) is used for demonstration feasibility.

# 7. 	Key Features & Requirements

## 7.1. 	Functional Requirements

### Table 2: Functional Requirements

## 7.2. 	Quality Attributes

Table 3: Quality Attribute

# 8. 	Constraints and Assumptions

## 8.1. 	Constraints

Table 4: Description of Constraints

## 8.2. 	Assumptions.

Table 5: Assumptions of the System

# 9. 	Target Users

Table 6: User Group Description

# 10. 	Technology Stack

Frontend: Next.js 14, React 18, TypeScript, Tailwind CSS.

Backend: Node.js, Python (RESTful API).

Database: PostgreSQL, Redis, AWS S3/Cloudinary.

AI Integration: OpenAI Whisper API / Faster-Whisper for Vietnamese Speech-to-Text (ASR), combined with Gemini Flash / GPT-4o-mini for structured JSON Schema extraction.

Deployment: Visual Studio Code

Tools: GitHub, Postman, Figma, Zalo/Discord, Trello

# 11. 	Methodology and Development Plan

## 11.1. Methodology

### Figure 1: Scrum Process

Scrum is an iterative and incremental agile software development framework for managing software projects and product or application development.

Scrum focuses on project management institutions that are difficult to plan

Mechanisms of empirical process control, where feedback loops that constitute the core management technique are used as opposed to traditional command-and-control management

Its approach to planning and managing projects is to bring decision-making authority to the level of operation properties and certainties.

Why did we choose the Scrum process to develop the system?

Chose Scrum for its flexibility and iterative nature.

Easily adapts to changing needs and new features.

Continuous improvement through sprint feedback.

Early issue detection and resolution.

Reduces risks from inexperience and changing requirements

## 11.2. Development Plan

Table 7: Development Plan

# 12. 	System Architecture Overview

### Figure 2: System Context Diagram

System Admin :

Logs in, logs out, and manages account security settings (password change).

Adds, edits, locks, or activates attribute field in the system.

Creates and manages Principal accounts for each individual preschool.

Views the list of registered schools and their current operational status.

Configures global system parameters.

Views critical audit logs and system activity records.

Principal (User):

Views critical audit logs and system activity records.

Manages school profiles, academic year details, and internal school data.

Manages class lists and assigns head teachers to respective classes.

Creates, locks, and manages teacher accounts within their assigned school scope.

Manages student and parent profiles and establishes correct parent-student relationships.

Sets allowed time windows for parents to view simulated class camera streams.

Accesses overall school dashboards to monitor attendance, health trends, and journal submission rates..

Teacher:

Views assigned classes and performs student daily attendance tracking.

Sets default activity statuses (eating, sleeping, learning) for the entire class simultaneously.

Records exception cases for specific students (e.g., loss of appetite, coughing).

Inputs daily journals using Vietnamese voice-to-text AI integration.

Manages fallback manual data entry if AI services or network connectivity experience issues.

Reviews, edits, attaches activity photos, and approves/publishes final daily journals.

Receives, views, and responds to feedback and notes sent by parents.

Parent:

Logs in to the system and views daily journal records exclusively for their own child.

Receives push notifications whenever new daily journals are published.

Views detailed timelines including meal times, sleep logs, health status, and approved activity photos.

Sends "Read" confirmations and submits feedback notes to class teachers.

Accesses simulated classroom video/livestream feeds strictly within designated time slots and authorized classes.

Manages consent regarding the usage of their child's photos and camera monitoring features.

AI Service (AI Processing Core):

Receives audio recordings submitted by teachers via Web API.

Converts Vietnamese voice input into structured text using Speech-to-Text (ASR).

Processes unstructured transcriptions via LLM to extract and map data into standard JSON Schemas for daily journal.

# 13. 	Potential Risks and Mitigation Strategies

Table 8: Risk Management Strategies

# 14. 	Expected Outcomes

Table 9: Project Deliverables and Descriptions

# 15. 	References

Table 10: References

| Project acronym | KL | KL | KL | KL |

| --- | --- | --- | --- | --- |

| Project Tittle | KinderLog - Preschool daily journal & reporting system with multimodal AI Integration | KinderLog - Preschool daily journal & reporting system with multimodal AI Integration | KinderLog - Preschool daily journal & reporting system with multimodal AI Integration | KinderLog - Preschool daily journal & reporting system with multimodal AI Integration |

| Start Date | 27 August 2026 | 27 August 2026 | End Date |  |

| Lead  Institution | International School, Duy Tan University | International School, Duy Tan University | International School, Duy Tan University | International School, Duy Tan University |

| Project Mentor | M.Sc. Nhat, Nguyen Minh | M.Sc. Nhat, Nguyen Minh | M.Sc. Nhat, Nguyen Minh | M.Sc. Nhat, Nguyen Minh |

| Project  Manager & contact details | Khanh, Ho Ngoc Dang Email: hongocdangkhanh12b2@gmail.com Tel: 0859890207 ID: 28210203983 | Khanh, Ho Ngoc Dang Email: hongocdangkhanh12b2@gmail.com Tel: 0859890207 ID: 28210203983 | Khanh, Ho Ngoc Dang Email: hongocdangkhanh12b2@gmail.com Tel: 0859890207 ID: 28210203983 | Khanh, Ho Ngoc Dang Email: hongocdangkhanh12b2@gmail.com Tel: 0859890207 ID: 28210203983 |

| Partner Organization | Duy Tan University | Duy Tan University | Duy Tan University | Duy Tan University |

| Project Web URL |  |  |  |  |

| Team members | Name | Email | Email | Email |

| 28211406961 | Anh, Nhat Le | anhnhatle1904@gmail.com | anhnhatle1904@gmail.com | anhnhatle1904@gmail.com |

| 28219106936 | Bao, Ho A | hoabao1@dtu.edu.vn | hoabao1@dtu.edu.vn | hoabao1@dtu.edu.vn |

| 28214827896 | Tu, Tran Van | tutran270404@gmail.com | tutran270404@gmail.com | tutran270404@gmail.com |

| 27211202824 | Duy, Vo Le | duyvole9@gmail.com | duyvole9@gmail.com | duyvole9@gmail.com |

| M.Sc. Nhat, Nguyen Minh Mentor | Signature | Date |

| --- | --- | --- |

| Khanh, Ho Ngoc Dang Student ID: 28210203983 Scrum Master | Signature | Date |

| Anh, Le Nhat Student ID: 28211406961 Team Member | Signature | Date |

| Bao, Ho A Student ID: 28219106936 Team Member | Signature | Date |

| Tu, Tran Van Student ID: 28214827896 Team Member | Signature | Date |

| Duy, Vo Le Student ID: 27211202824 Team Member | Signature | Date |

| Version | Date | Comments | Author |

| --- | --- | --- | --- |

| 1.0 | August 27, 2026 | Initial Release | All member |

|  |  |  |  |

| TEAM MEMBERS | TEAM MEMBERS |

| --- | --- |

| Khanh, Ho Ngoc Dang | Email: hongocdangkhanh12b2@gmail.com  Student ID: 28210203983  Role: Scrum Master / Project Leader / Fullstack Developer  Description: Manages overall project progress, Agile/Scrum processes, and task distribution among team members. Leads system architectural design, manages multi-tenant configuration, and develops core fullstack modules including administrative dashboards and critical system workflows. |

| Anh, Le Nhat | Email: anhnhatle1904@gmail.com Student ID: 28211406961 Role: Backend Developer Description: Responsible for designing and implementing RESTful APIs using NestJS, database schema design (PostgreSQL/Redis), and role-based access control (RBAC). Integrates third-party services, object storage (AWS S3/Cloudinary), and handles multi-tenant data isolation logic. |

| Bao, Ho A | Email: hoabao1@dtu.edu.vn Student ID: 28219106936 Role: Fullstack Description: Focuses on building the AI Data Processing Pipeline (Whisper ASR + LLM Voice-to-JSON Schema conversion). Develops end-to-end integration between AI services and backend endpoints, as well as supporting responsive UI components for daily journal management. |

| Tu, Tran Van | Email: Tu, Tran Van Student ID: 28214827896 Role: Frontend Developer Description: Focuses on developing responsive web interfaces using Next.js 14, React 18, and Tailwind CSS. Prioritizes mobile-friendly user experiences for Teacher and Parent portals (quick voice recording UI, daily timelines, and HLS.js video streaming) while ensuring seamless cross-device desktop compatibility. |

| Duy, Vo Le | Email: duyvole9@gmail.com Student ID: 27211202824 Role: Backend Developer Description: Develops backend modules for report generation (PDF/Excel exports) and notifications. Responsible for writing automated unit/integration tests, defining QA/test cases, evaluating AI processing accuracy, and conducting system security/performance testing. |

|  | SUPERVISOR |

| --- | --- |

| Nhat, Nguyen Minh | Email: nhatnm2010@gmail.com  Degree: ThS - Master of Science  Tel: 0905125143  Faculty: SCS |

| Feature | Traditional Chat Group(Zalo, FB) | School Management Software (Kidsonline,..) | General AI tools(ChatGPT, Gemini) | KinderLog (Proposed Solution) |

| --- | --- | --- | --- | --- |

| Journal Data Input Method | Manual (Typing/Messaging per child) | Manual (Selecting tick-boxes or form filling per child) | General Prompting (Lacks school operational context) | Vietnamese Natural Voice Input (Voice-to-JSON) & Fast Exception Handling |

| Automated Data Extraction | No | No | Yes (Unstructured, lacks standardized school schema) | Yes (AI Whisper + LLM extraction into JSON Schema) |

| Classroom Camera Supervision | No | Yes (Requires expensive physical IP Camera hardware) | No | Yes (Simulated Stream Video/HLS with class-based RBAC) |

| Multi-Tenant Administration | No | Single-school or costly enterprise customization | No | Yes (Strict separation of System Admin & Principal - Multi-tenant) |

| ID | Requirement Name | Description |

| --- | --- | --- |

| FR01 | Multi-school and Principal Account Management | Allows the System Admin to add, update, delete, activate, or lock preschool accounts; create Principal accounts; configure system parameters; and monitor Cloud/AI storage resources. |

| FR02 | School Directory Management | Allows the Principal to manage classes, assign homeroom teachers, and manage student and parent profiles only within the authorized school. |

| FR03 | School Dashboard and Report Export | Provides the Principal with school-wide statistics on journal completion, attendance, nutrition, and health alerts, with options to export consolidated reports in PDF and Excel formats. |

| FR04 | AI Voice-based Journal Entry | Allows teachers to record natural Vietnamese speech. The system converts the recording into text and automatically fills a structured daily-journal form covering meals, sleep, learning, play, health, emotions, and notable observations. |

| FR05 | Bulk Logging and Exception Handling | Allows teachers to apply common daily statuses to all present children in a class, then quickly override the information for children with exceptions such as poor appetite, coughing, crying, or other unusual conditions. |

| ID | Requirement Name | Description |

| --- | --- | --- |

| QA01 | Performance | Normal API requests should respond in under 500 ms. A 15-second audio recording should be processed by the Voice-to-JSON pipeline in under 3.0 seconds, and the simulated video stream should play smoothly without noticeable interruption. |

| QA02 | Security and Privacy | Uses JWT or OAuth2 authentication, four-level RBAC (System Admin, Principal, Teacher, Parent), and Argon2 or bcrypt password hashing. Personal information, journals, and images of children must be protected from unauthorized cross-school or cross-class access. |

| QA03 | Usability and Responsiveness | Provides a responsive web interface: desktop-oriented screens for System Admin and Principal, workflows for Teacher and Parent. Core tasks must remain clear and usable on common screen sizes. |

| QA04 | Scalability and Tenant Isolation | Supports multiple preschools through a multi-tenant design. Each school's data and administration scope must remain isolated while the System Admin can manage the platform centrally. |

| QA05 | Reliability and Human Oversight | AI output is stored as a draft and must be checked by the responsible teacher before publication. The system must not provide automatic medical diagnoses or send unapproved journal content to parents. |

| QA06 | AI Processing Accuracy | During project evaluation, Vietnamese speech recognition should achieve more than 92% accuracy and structured JSON extraction should achieve more than 90% accuracy on the agreed test dataset. |

| Constraint | Description | Acceptance Guidelines |

| --- | --- | --- |

| Timeline | The project must be completed within 12 weeks, organized into three four-week Agile/Scrum sprints. | Each sprint must deliver its planned modules, and the core PDJRS system must be deployed and ready for demonstration by the end of Sprint 3. |

| Human Resources | The project is developed by fiveSoftware Engineering students with assigned responsibilities for architecture, AI/backend,core backend/reporting, frontend, and quality assurance. | The solution must remain feasible for the team's skills and schedule, with clear module ownership and coordinated integration testing. |

| Tools and Technologies | Frontend: Next.js 14, React 18, TypeScript, Tailwind CSS, Zustand, and HLS.js / HTML5 Video. Backend: NestJS and RESTful API. Data services: PostgreSQL, Redis, and AWS S3 or Cloudinary. AI: Whisper or Faster-Whisper with Gemini Flash or GPT-4o-mini. | The implementation must follow the selected multi-tier architecture and demonstrate stable integration among the web client, API, database, AI pipeline, storage, and media components. |

| AI Service Dependency | Speech recognition and structured extraction depend on available AI services and a stable network connection | The Voice-to-JSON workflow must handle service errors safely, retain editable input where possible, and never publish incomplete	AI output automatically. |

| Camera Simulation | The graduation project does not integrate physical RTSP IP-camera infrastructure.Classroom supervision is demonstrated through an HLS stream or looped video source. | The demo must play smoothly, restrict each parent to the child's assigned class, and enforce the configured viewing schedule. |

| Scope and Safety | The system records and reports daily activities but does not provide automatic medical diagnosis or treatment advice. AI-generated journals remain drafts until teacher approval. | No medical diagnosis is displayed, and no journal or notification is published before the teacher explicitly reviews and approves it. |

| Privacy and Access Control | The system processes sensitive personal information and images of preschool children across multiple schools. | All protected functions must enforce authentication, four-role RBAC, school-level tenant isolation, class-level camera authorization, and secure password storage. |

| Constraint | Description | Acceptance Guidelines |

| Devices and Interface | Users access KinderLog exclusively through modern web browsers across desktop and mobile devices (Responsive Web Application). The web interfaces for System Admin and Principal are optimized for desktop resolution, while the web interfaces for Teacher and Parent are tailored for mobile web browsers to support on-the-go interaction. | The system must be fully accessible via web browsers (Chrome, Safari, Edge) without requiring native mobile application installation. All UI/UX flows must dynamically adapt to mobile and desktop screen sizes using responsive web design. |

| Cloud and Media Resources | System operation depends on database, cache, object-storage, notification, and media-hosting resources available in the selected	deployment environment. | The deployed demo must preserve journal data, load approved images, deliver notifications, and provide authorized access to the configured video source. |

| Assumption | Description |

| --- | --- |

| Internet Availability | Schools and users have a stable internet connection for web access, AI processing, notifications, report export, and video playback. |

| Modern Devices and Browsers | System Admins, Principals, Teachers, and Parents use supported desktop or mobile devices with updated web browsers. |

| Assumption | Description |

| Microphone and Audio Quality | Teachers grant browser microphone permission and provide sufficiently clear Vietnamese speech for the ASR service to process. |

| AI Service Availability | The selected ASR and LLM services remain available during development, testing, and the graduation-project demonstration. |

| Accurate School Data | Authorized school staff provide correct information about schools, classes, teachers, children, parents, schedules, and parent-child relationships. |

| Teacher Review Responsibility | Teachers review and correct every AI-generated draft before publishing it to parents, especially health-related or unusual observations. |

| Authorized Data and Images | The school is responsible for ensuring that the personal data and activity photos used in the system are authorized for the intended educational and demonstration purposes. |

| Camera Demo Source | A valid HLS stream or looped classroom video and the permitted viewing hours are configured for each demonstration class. |

| Cloud Resource Availability | The selected hosting, PostgreSQL, Redis, object-storage, and media services provide adequate capacity for the project demonstration. |

| User Group | Usage | Benefits |

| --- | --- | --- |

| System Administrators (Super Admin) | - Manage the list of preschool schools across the system. - Create, activate, deactivate, and manage school accounts. - Create and manage Principal accounts for each school. - Configure system  parameters and access permissions. - Monitor Cloud storage and AI resources. - Manage the multi-tenant system environment. | - Centrlized management of multiple preschool schools. - Clear control over school accounts, permissions, and system resources. - Improve system security and scalability. - Support centralized monitoring of the entire platform. |

| Principal / School Admin | - Manage classes, teachers, students, and parents within the assigned school. - Assign teachers to classes and manage school information. - View the school Dashboard with statistics on journal completion, attendance, health, and nutrition. - Monitor the overall status of classes. - Export aggregated reports in PDF/Excel format. | - Provide a centralized overview of school operations. - Help management monitor journal completion, attendance, health, and nutrition statistics. - Support data-driven school management. - Reduce the effort required to prepare reports. |

| Teachers | - Take attendance and record children's daily activities. - Record natural Vietnamese speech through the web interface. - Use AI to convert speech into structured daily journal information. - Apply bulk logging for common activities such as eating, sleeping, and learning. - Quickly identify and edit exceptions for individual children. - Review and correct AI-generated journal drafts. - Attach approved activity photos. - Approve and publish daily journals to parents. | - Reduce the time and workload required for manual journal entry. - Simplify recording activities for an entire class. - Allow teachers to focus on exceptional cases instead of repetitive data entry. - Improve consistency and timeliness of information. - Reduce daily journal preparation time significantly. |

| Parents | - View the child's daily journal and activity timeline. - View information about eating, sleeping, learning, health, and emotions. - Receive notifications when a journal is published. - Confirm that the journal has been read. - Send feedback or notes to teachers. - Access the classroom Camera Livestream/Video Demo during permitted hours. - View only the camera stream of the class in which their child is enrolled. | - Receive timely information about the child's daily activities. - Better understand the child's daily routine and condition. - Improve communication between parents and teachers. - Follow the classroom environment through the Camera Demo. - Ensure secure, class-based access to camera content. |

| AI Processing Core | - Process Vietnamese speech using Speech-to-Text (Whisper/Faster-Whisper). - Analyze the generated transcript using an LLM. - Extract unstructured information into a standardized JSON Schema. - Automatically populate the daily journal form. - Support the Human-in-the-loop process so teachers can review and correct AI-generated information before publication. | - Automate the conversion of natural Vietnamese speech into structured journal data. - Reduce manual data-entry workload for teachers. - Standardize journal information for storage and reporting. - Support faster and more consistent daily journal creation. |

| No. | Task Name | Duration (Day(s)) | Start | Finish | Effort work (hrs.) |

| --- | --- | --- | --- | --- | --- |

| 1 | Initial | 7 | 20/08/2026 | 31/08/2026 | 96 |

| 1.1 | Discuss the project idea | 2 | 20/08/2026 | 21/08/2026 | 16 |

| 1.2 | Gathering Requirement & SRS Analysis | 3 | 23/08/2026 | 24/08/2026 | 24 |

| 1.3 | Project’s Kick- off Meeting | 1 | 25/08/2026 | 25/08/2026 | 8 |

| 1.4 | Create Proposal Document | 3 | 26/08/2026 | 28/08/2026 | 24 |

| 1.5 | Create Documents | 3 | 29/08/2026 | 31/08/2026 | 24 |

| 2 | Development | 84 | 03/09/2026 | 25/11/2026 | 1200 |

| 2.1 | Sprint 1 | 19 | 03/09/2026 | 30/09/2026 | 400 |

| 2.2 | Sprint 2 | 24 | 01/10/2026 | 28/10/2026 | 400 |

| 2.3 | Sprint 3 | 21 | 29/10/2026 | 25/11/2026 | 400 |

| 3 | Project’s Retrospective Meeting | 1 | 26/11/2026 | 26/11/2026 | 8 |

| 4 | Final Release | 1 | 27/11/2026 | 27/11/2026 | 8 |

| Risk | Impact | Mitigation Strategy |

| --- | --- | --- |

| Data privacy & sensitive information exposure (children’s profiles, photos, videos, health-related notes, and parent information) | Data leakage, privacy violations, loss of parents’ trust, and potential legal or policy issues | - Apply Role-Based Access Control (RBAC) and least-privilege permissions. - Encrypt data in transit (HTTPS) and at rest (database/object storage). - Store sensitive media in private storage. - Maintain logging and audit trails for sensitive data access. |

| Unauthorized access to children’s records | Unauthorized users may view, modify, or download children’s personal information, journals, photos, or reports | - Implement secure authentication using hashed passwords and JWT/refresh tokens. - Apply role-based authorization to protected APIs. - Use session expiration and rate limiting. - Regularly review user permissions and access logs. |

| Improper sharing of children’s photos/videos | Children’s images or videos may be exposed to unauthorized parents, teachers, or external users, causing privacy and reputational risks | - Separate private, classroom-shared, and parent-only content. - Require authorization before viewing or downloading media. - Use private object storage and temporary signed URLs. - Allow authorized staff to review and remove shared media. |

| AI hallucination / incorrect interpretation of multimodal data | AI may generate inaccurate observations or reports about a child’s activities, behavior, or development, potentially misleading teachers and parents | - Use AI as an assistant rather than the final decision-maker. - Require teacher review before AI-generated reports are published. - Clearly label AI-generated content. - Use confidence thresholds and periodic AI evaluation. |

| Incorrect AI analysis of children’s images/videos | AI may incorrectly identify activities, objects, behaviors, or interactions, resulting in inaccurate daily journals or reports | - Allow teachers to edit, reject, or correct AI-generated observations. - Maintain human-in-the-loop verification. - Avoid sensitive or high-impact conclusions based solely on AI analysis. - Test AI with diverse classroom scenarios and media quality conditions. |

| Prompt injection / malicious content in user input or uploaded media | AI may generate unsafe or irrelevant outputs, follow malicious instructions, or reveal internal system information | - Treat uploaded content as data, not instructions. - Sanitize and validate user inputs. - Apply system-level AI guardrails. - Never expose API keys, passwords, or system secrets to the AI context. - Apply input/output filtering for suspicious content. |

| Poor quality of uploaded photos/videos/audio | AI may fail to process media correctly, resulting in incomplete or inaccurate journal entries and reports | - Validate file format, size, resolution, and duration before processing. - Provide clear upload guidelines for teachers. - Detect corrupted or unsupported files. - Provide manual journal/report creation when AI processing fails. |

| Performance & scalability (media processing and AI response latency) | Slow media processing and AI responses may reduce teacher productivity and create a poor user experience | - Use asynchronous processing for large media and AI tasks. - Use background queues for media processing. - Compress and optimize uploaded media when appropriate. - Cache frequently requested data when safe. - Conduct load testing and define performance targets. |

| Security vulnerabilities in authentication, file upload, and storage | Attackers may gain unauthorized access, upload malicious files, or compromise stored data | - Validate file types, MIME types, and file sizes. - Scan uploaded files for malware where applicable. - Store files in private buckets/storage. - Use signed URLs for temporary media access. - Conduct regular security testing based on OWASP Top 10. |

| Data loss or accidental deletion | Children’s journals, reports, photos, and videos may be permanently lost, affecting historical records and parent communication | - Implement automated database and object-storage backups. - Use soft deletion for important records. - Restrict deletion permissions to authorized users. - Maintain backup retention and recovery procedures. - Periodically test backup restoration. |

| Notification mismatch or delivery failure | Parents may not receive important updates about their child’s daily journal, activities, or reports | - Link notifications to authenticated user IDs. - Store notification delivery and read status. - Provide in-app notification history. - Implement retry mechanisms for failed notifications. - Allow users to mark notifications as read or clear them. |

| User adoption & usability risk | Teachers may find the system complicated or time-consuming, resulting in low adoption and continued reliance on manual processes | - Design simple and teacher-friendly workflows. - Minimize the steps required to create daily journals. - Provide guided onboarding and clear instructions. - Allow teachers to easily review and edit AI-generated content. - Collect user feedback and improve the system iteratively. |

| Deliverable | Description |

| --- | --- |

| Application | A functional web-based platform for managing preschool children’s daily journals and reports. The system supports teachers in recording daily activities, uploading photos/videos, managing children’s information, and generating reports for parents. The application integrates Multimodal AI to process text, images, and videos to assist in generating accurate and meaningful journal entries and reports. |

| Source Code | Complete source code repository for the frontend and backend, well-structured, documented, and version-controlled to support maintenance, testing, and future enhancements. |

| AI Knowledge Base & Processing Pipeline | An AI data-processing pipeline supporting the ingestion, preprocessing, analysis, and storage of text, images, and videos. The pipeline provides structured data and relevant context for Multimodal AI to generate journal entries and reports based on actual classroom data. |

| Technical Documentation | Proposal, Project Plan, Product Backlog/User Stories, Architecture Design, Database Design, UI Design, API Specification, Multimodal AI Design, Test Plan & Test Cases, and Deployment Guide. The AI documentation covers multimodal data processing, AI integration, output validation, and system guardrails. |

| Evaluation & Testing Report | Results of functional testing and system/AI quality evaluation, including AI-generated content accuracy, image/video analysis accuracy, processing success rate, response time, performance, security, and usability evaluation. |

| Demo Video | A recorded demonstration showing the core workflows, including child profile management, daily journal creation, photo/video upload, Multimodal AI-assisted journal generation, parent report generation, and basic administration functions (if included). |

| Final Report | A comprehensive final report covering project objectives, methodology, system analysis and design, implementation, Multimodal AI integration, key results, challenges and risks, evaluation findings, and recommendations for future development. |

| No. | References | Document Information |

| --- | --- | --- |

| 1 | Multimodal AI / Large Language Models | https://ai.google.dev/gemini-api/docs |

| 2 | Vision Guide – Image Understanding | https://ai.google.dev/gemini-api/docs/vision |

| 3 | Generative AI / Large Language Models | https://ai.google.dev/gemini-api/docs |

| 4 | Retrieval-Augmented Generation (RAG) | https://www.promptingguide.ai/techniques/rag |

| 5 | Computer Vision | https://docs.opencv.org/ |

| 6 | Web Application Backend Development | https://nodejs.org/docs/latest/api/ |

| 7 | Frontend Web Development | https://react.dev/ |

| 8 | Database Management | https://www.mongodb.com/docs/ |

| 9 | RESTful API Design | https://restfulapi.net/ |

| 10 | Web Application Security | https://owasp.org/www-project-top-ten/ |

| 11 | Authentication & Authorization | https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html |

| 12 | Data Privacy & Protection | https://www.unicef.org/globalinsight/reports/policy-guidance-ai-children |

| 13 | Early Childhood Education | https://www.unicef.org/early-childhood-development |

| 14 | Scrum / Agile Project Management | https://scrumguides.org/scrum-guide.html |

| 15 | Software Engineering / Agile Development | https://www.atlassian.com/agile/scrum |
