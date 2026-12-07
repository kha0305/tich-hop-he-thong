<!-- Nguồn: C2SE.26_Proposal_Edit.docx -->

International School

Capstone Project 2

CMU-SE 451 – C2SE.26

PROPOSAL DOCUMENT

Version 1.2

Date: February 10, 2026

Intelligent Virtual Staging for Interior

Design and Layout

Submitted by

Nguyen Tu

Nguyen Le Gia Han

Truong Thi My Quyen

Nguyen Phuc Hung

Nguyen Phuc Hung

Approved by

Nguyen Minh Nhat, M.Sc.

Proposal Review Panel Representative:

Name			Signature		Date

Capstone Project 2- Mentor:

Name			Signature		Date

Da Nang, 10 February 2026

PROJECT INFORMATION

REVISION HISTORY

LIST OF FIGURES

Figure 1. System Context Diagram	4

LIST OF TABLES

Table 1. Comparison	6

Table 2. Key Feature Description	12

Table 3. Quality Attributes	13

Table 4. Timeline	14

Table 5. Rating Scale	15

Table 6. Rating Scale	15

Table 7. Development costs estimation	16

Table 8. Development costs estimation	16

Table 9. Total cost estimation	17

Table 10. Description detail project	17

Table 11. Constraint	17

# Project Title

Intelligent Virtual Staging for Interior Design and Layout

# Project Overview

VirtuSpace is a web-based intelligent interior design platform that leverages artificial intelligence and 3D visualization technology to support users in furniture selection, spatial planning, and online purchasing decisions. The system focuses on providing an accessible, intuitive, and interactive digital environment where users can transform empty or existing room images into fully staged 3D interior designs with personalized furniture recommendations.

The core functionality includes AI-powered room analysis and furniture recommendation, interactive 3D room visualization, and seamless e-commerce integration. Users upload room images or provide spatial specifications, and the system analyzes dimensions, style preferences, and layout constraints to suggest suitable furniture items from an integrated product catalog. Recommended items are automatically arranged in a 3D virtual environment that users can explore, modify, and customize in real time through a web interface.

The platform also integrates e-commerce features including product browsing, shopping cart management, and online payment processing in sandbox mode, enabling users to purchase selected items directly from the visualized design. An administrative interface is included to manage product catalogs, 3D model libraries, AI recommendation parameters, and system configurations, ensuring data consistency and operational reliability.

Overall, VirtuSpace aims to bridge the gap between imagination and reality in interior design by combining AI-driven decision support with immersive 3D visualization, reducing purchase uncertainty and enhancing the online furniture shopping experience in a technically sound and user-centered manner.

# Project Background and Motivation

E-commerce has transformed consumer shopping behavior, with global online furniture sales reaching approximately USD 254 billion in 2023. However, online furniture shopping faces significant challenges: consumers struggle to visualize how products will fit within their living spaces, leading to high purchase abandonment rates (22%) and return rates exceeding 30% in some categories.

Current solutions are fragmented—offering either basic 2D planning tools or static product catalogs, but rarely integrating AI recommendations with real-time 3D visualization. Existing 3D design software often requires technical expertise and expensive licenses, limiting accessibility.

In Vietnam, e-commerce growth in home furnishing categories has accelerated, yet consumer express similar concerns about spatial compatibility and style coherence. The absence of integrated decision-support tools results in inefficient shopping processes, suboptimal decisions, and buyer dissatisfaction.

ViturSpace addresses this gap by providing an accessible platform that automatically analyzes rooms, recommends appropriate furniture, and delivers interactive 3D visualization within a seamless purchasing workflow—empowering users to make confident, informed interior design decisions.

# 4.  Proposed Solution

VirtuSpace is a web-based platform integrating AI recommendation, interactive 3D visualization, and e-commerce functionality. Users upload room photographs or floor plans and input preferences; the system uses AI-based image analysis to extract dimensions and style attributes, then generates personalized furniture recommendations displayed in an interactive 3D room model.

The platform features full e-commerce capabilities including product browsing, shopping cart, and online payment in sandbox mode. An administrative interface manages product inventories, 3D models, and AI parameters.

Built with ReactJS frontend, Three.js for 3D rendering, Node.js/Express backend, and MySQL/PostgreSQL database, VirtuSpace emphasizes performance, security, and scalability for future enhancements such as AR integration.

Figure 1. System Context Diagram

# 5. Related Works or Projects on the Market

The digital interior design and furniture visualization market has grown substantially, with numerous platforms offering room planning, 3D modeling, and shopping integration. These solutions aim to improve online furniture purchasing decisions by helping users visualize products in their spaces. Notable examples include Planner 5D, a popular 3D home design tool with millions of users offering extensive object libraries and floor plan creation; IKEA Place, an augmented reality (AR) mobile app allowing users to preview IKEA furniture in their rooms using smartphone cameras; Houzz, a comprehensive platform combining inspiration galleries, product marketplace, and basic design tools; and Modsy, a service providing professional 3D renderings based on user-uploaded photos for a subscription fee. These platforms demonstrate diverse approaches ranging from DIY design tools to professional design services. However, many existing solutions either lack AI-driven personalized recommendations, require manual furniture selection and placement, operate only on mobile AR platforms, or involve costly professional services—leaving an opportunity for VirtuSpace to address these gaps with a unified web-based solution combining automated AI recommendation, interactive 3D visualization, and seamless e-commerce integration specifically tailored to everyday users.

Table 1. Comparison

# 6. Objectives and Deliverables

## 6.1. Objectives

Objective 1: Provide AI-Assisted Room Analysis and Furniture Recommendation

Measurable Goal:

The system enables users to upload room images or input spatial specifications, which are analyzed by AI to extract dimensions, style characteristics, and layout constraints. Based on this analysis, the system automatically generates personalized furniture recommendations from the product catalog.

Success Criteria:

Users can successfully upload room images through the web interface.

AI algorithms extract room dimensions, architectural features, and style attributes from uploaded images.

The system generates a list of recommended furniture items matching room specifications and user preferences.

Recommendations are ranked by relevance score and stored in the database.

Backend APIs for image upload, analysis, and recommendation pass functional testing via Postman.

Objective 2:  Enable Interactive 3D Visualization of Interior Designs.

Measurable Goal:

The system provides real-time 3D visualization of recommended furniture items positioned within the user's room, allowing interactive exploration, modification, and customization through a web-based interface.

Success Criteria:

Users can view recommended furniture automatically arranged in a 3D room model.

The 3D environment is rendered correctly in modern web browsers using Three.js or similar libraries.

Users can interact with the 3D scene: rotate view, zoom, pan, and select individual furniture items.

Users can add, remove, or replace furniture items within the 3D visualization.

Changes to the 3D layout are reflected in real time without page refresh.

Objective 3: Integrate E-Commerce Functionality for Seamless Purchasing.

Measurable Goal:

The system integrates e-commerce features enabling users to browse products, add selected furniture items to a shopping cart, and complete purchases through an online payment gateway in sandbox mode.

Success Criteria:

Users can browse the furniture catalog with filtering and search capabilities.

Users can add items from 3D visualizations or product pages to a shopping cart.

Shopping cart displays selected items with quantities, prices, and total cost.

Users can proceed to checkout and complete payment through integrated payment gateway (sandbox/test mode).

Order information is stored in the database with transaction records.

Backend APIs for cart management, order processing, and payment integration pass functional testing.

Objective 4: Provide Product Catalog and Inventory Management.

Measurable Goal:

The system maintains a comprehensive product catalog including furniture specifications, 3D models, images, pricing, and availability status, managed through an administrative interface.

Success Criteria:

Product catalog includes detailed information: name, category, dimensions, materials, price, stock status, and 3D model files.

Each product is associated with a 3D model compatible with the visualization engine.

Users can search and filter products by category, style, price range, and dimensions.

Product data is stored in a relational database with proper normalization.

APIs for product retrieval and filtering return accurate and complete results.

Objective 5:  Enable User Account Management and Personalization

Measurable Goal:

The system provides secure user authentication and allows users to save design projects, track order history, and manage personal preferences.

Success Criteria:

Users can register, log in, and log out using secure JWT-based authentication.

Authenticated users can save multiple design projects with associated room data and furniture selections.

Users can view and reload previously saved projects.

Users can access order history and track purchase status.

User passwords are hashed and stored securely in the database.

Session management and token expiration are enforced correctly.

Objective 6:   Provide Admin Dashboard for System and Content Management.

## Measurable Goal:

## The system provides an administrative interface enabling authorized administrators to manage product catalogs, 3D model libraries, user accounts, orders, and system configurations.

## Success Criteria:

## Administrators can securely access the admin dashboard through role-based authentication.

## Administrators can create, edit, deactivate, and delete product entries including descriptions, prices, images, and 3D models.

## Administrators can upload and manage 3D model files linked to products.

## Administrators can view user accounts and order records for support purposes.

## Administrators can configure AI recommendation parameters and system settings.

## Administrative actions are logged for audit and monitoring purposes.

## 6.2. Deliverable

Deliverable 1: Functional VirtuSpace Web Application Prototype

A fully functional web-based application demonstrating core features including user authentication, room image upload, AI-powered furniture recommendation, interactive 3D visualization, and integrated e-commerce functionality.

Deliverable 2: AI-Based Room Analysis and Recommendation Module

An AI-powered module that processes uploaded room images, extracts spatial and stylistic attributes, and generates personalized furniture recommendations ranked by relevance and compatibility.

Deliverable 3: Interactive 3D Visualization Module

A real-time 3D rendering engine integrated into the web interface, enabling users to explore, customize, and interact with virtual room layouts populated with recommended furniture models.

Deliverable 4: E-Commerce and Shopping Cart Module

A complete e-commerce system including product browsing, filtering, shopping cart management, checkout workflow, and payment gateway integration in sandbox mode.

Deliverable 5: Product Catalog and 3D Model Library

A comprehensive furniture product catalog with detailed specifications, images, pricing, and associated 3D models stored and managed through the backend database.

Deliverable 6: User Account and Project Management Module

A secure user authentication and profile management system allowing users to register, log in, save design projects, and track purchase history.

Deliverable 7: Administrative Dashboard

An administrative interface for authorized users to manage products, 3D models, user accounts, orders, and system configurations, with role-based access control enforced.

# 7. Scope

## 7.1. In Scope

The VirtuSpace project includes the following functionalities within its defined scope:

User-Facing Features:

User registration, authentication, and secure login using JWT-based mechanisms.

Room image upload and spatial parameter input through web forms.

AI-powered room analysis extracting dimensions, style, and layout characteristics.

Personalized furniture recommendation based on room analysis and user preferences.

Interactive 3D visualization of recommended furniture arrangements in virtual room environments.

Real-time manipulation of 3D layouts: adding, removing, repositioning, and replacing furniture items.

Product catalog browsing with search and filtering by category, style, price, and dimensions.

Shopping cart functionality for selecting and managing items for purchase.

Checkout and payment processing through integrated payment gateway (sandbox/test mode).

Saving and loading of design projects for authenticated users.

Order history tracking and status monitoring.

Basic user profile management and preference settings.

Administrative Features:

Product catalog management: create, edit, delete, and update product information including descriptions, specifications, pricing, and images.

3D model library management: upload, associate, and maintain 3D models linked to products.

User account monitoring and support (view accounts, order records).

Order management and fulfillment tracking.

AI recommendation parameter configuration.

System configuration and settings management.

Audit logging of administrative actions.

System and Technical Scope:

Backend RESTful APIs supporting all core functionalities.

Integration with AI/ML services for image analysis and recommendation algorithms.

Real-time 3D rendering using Three.js or similar web-based graphics libraries.

Secure data storage using a relational database (MySQL/PostgreSQL).

Role-based access control distinguishing between users and administrators.

Payment gateway integration in sandbox/test mode (e.g., Stripe, PayPal sandbox).

Responsive web design compatible with desktop and tablet browsers.

## 7.2. Out of Scope

The following items are explicitly excluded from the scope of the VirtuSpace project:

Professional Interior Design Services:

Professional interior design consultation or personalized design services by human designers.

Custom architectural planning, structural modifications, or construction recommendations.

Detailed technical drawings or blueprints for contractors.

Advanced Features and Technologies:

Mobile native applications (iOS/Android).

Augmented Reality (AR) or Virtual Reality (VR) integration.

Real-time collaboration or multi-user design editing.

Video conferencing or live chat with interior designers.

Integration with smart home devices or IoT systems.

Production-Level E-Commerce Operations:

Live payment processing with real financial transactions (limited to sandbox mode).

Inventory synchronization with external suppliers or manufacturers.

Shipping logistics, fulfillment automation, or third-party logistics (3PL) integration.

Customer service ticketing or live support chat systems.

Content Creation and Manufacturing:

Creation of custom furniture designs or manufacturing services.

3D model generation from scratch for new products (system uses pre-existing models).

Photography or professional rendering services for product images.

Legal, Compliance, and Business Operations:

Legal contracts, terms of service enforcement, or dispute resolution mechanisms.

GDPR, CCPA, or region-specific compliance beyond basic data protection principles.

Marketing automation, CRM integration, or user analytics platforms.

Multi-currency support or international shipping configurations.

# 8. Key Features & Requirements

## 8.1. Key Features

Table 2. Key Feature Description

## 8.1. Quality Attributes

Table 3. Quality Attributes

# 9. Methodology and Tools

## 9.1. Methodology

This project follows the Agile Scrum methodology, which is suitable for developing a web-based system that integrates backend services, frontend interfaces, and external AI APIs. Agile Scrum enables iterative development, early feedback, and continuous refinement, which are essential when building features related to user interaction, emotional data handling, and AI-assisted support.

The development process is organized into time-boxed sprints, each focusing on a clearly defined set of functional features such as authentication, depression screening tests, emotion diary management, AI conversational support, and administrative management. At the end of each sprint, a working increment of the system is delivered and reviewed to ensure alignment with project goals and ethical constraints.

Scrum Process Overview:

Sprint Planning: Define sprint goals, select backlog items, and assign tasks to team members based on roles (Frontend, Backend, AI).

Daily Standups: Short daily meetings to report progress, identify blockers, and coordinate technical dependencies between Frontend, Backend, and AI components.

Sprint Review: Demonstrate implemented features such as test submission APIs, emotion diary flows, or AI chat integration, and collect feedback for improvement.

Sprint Retrospective: Evaluate team collaboration, technical decisions, and process efficiency to improve the next sprint.

Each sprint produces a functional and testable system increment, ensuring the project progresses steadily toward completion within academic constraints.

## 9.2. Tools

Frontend:

React.js: builds user interfaces.

Three.js: renders and interacts with 3D spaces.

Tailwind CSS: designs responsive interfaces.

Axios: communicates with backend APIs.

Backend:

Java: Building RESTful APIs.

JWT: User authentication and authorization.

Multer: Handling image uploads.

AI Integration:

Python: AI module development.

TensorFlow / PyTorch: Building and using ML models.

OpenCV: Input image processing.

Pre-trained models (YOLO, ResNet): Feature extraction and classification.

Database:

MongoDB: stores product, user, and order data.

Cloudinary / AWS S3: stores images and 3D models.

DevOps & Tools:

Git/GitHub: source code management.

Vercel/Railway: system deployment.

Postman: API testing.

# 10.Timeline

Table 4. Timeline

# 11.Risk Management

Table 5. Rating Scale

Table 6. Rating Scale

# 12. Budget and Resources

Table 7. Development costs estimation

Table 8. Development costs estimation

Table 9. Total cost estimation

Table 10. Description detail project

The explanation for the table

Amount of working hours = 5 members * 4 hours * 112 days

Other cost = 5 members * 0 USD

# 13. Project constraints

Table 11. Constraint

# 14. Conclusion

VirtuSpace is developed with the belief that everyone deserves access to intelligent tools that transform imagination into reality. By leveraging AI-driven spatial intelligence and immersive 3D visualization, the project empowers users with confidence in their interior design and furniture purchasing decisions. VirtuSpace does not replace professional designers but serves as an accessible tool for spatial awareness, creative exploration, and informed consumer choices.

Through ethical design, privacy protection, and validated AI recommendations, VirtuSpace emphasizes transparency, accuracy, and respect for individual preferences. The project democratizes design technology, reduces purchase uncertainty, and promotes sustainable consumption in furniture e-commerce. Ultimately, VirtuSpace represents a human-centered approach where innovation enhances everyday life through intelligent, accessible, and responsible design support.

# 15. Conclusion

| Project acronym | VIRTUAL SPACE | VIRTUAL SPACE | VIRTUAL SPACE | VIRTUAL SPACE |

| --- | --- | --- | --- | --- |

| Project Title | Intelligent Virtual Staging for Interior Design and Layout | Intelligent Virtual Staging for Interior Design and Layout | Intelligent Virtual Staging for Interior Design and Layout | Intelligent Virtual Staging for Interior Design and Layout |

| Start Date | 10 February 2026 | End Date |  |  |

| Lead Institution | International School, Duy Tan University | International School, Duy Tan University | International School, Duy Tan University | International School, Duy Tan University |

| Project Mentor | Nguyen Minh Nhat, M.Sc. | Nguyen Minh Nhat, M.Sc. | Nguyen Minh Nhat, M.Sc. | Nguyen Minh Nhat, M.Sc. |

| Scrum master / Project Leader & contact details | Nguyen Phuc Hung Email: hungnguyen23072004@gmail.com Tel: 0789423799 ID: 28219047998 | Nguyen Phuc Hung Email: hungnguyen23072004@gmail.com Tel: 0789423799 ID: 28219047998 | Nguyen Phuc Hung Email: hungnguyen23072004@gmail.com Tel: 0789423799 ID: 28219047998 | Nguyen Phuc Hung Email: hungnguyen23072004@gmail.com Tel: 0789423799 ID: 28219047998 |

| Partner Organization | Duy Tan University | Duy Tan University | Duy Tan University | Duy Tan University |

| Project Web URL |  |  |  |  |

| Team members | Name | Email | Email | Tel |

| 28219045322 | Nguyen Tu | nguyentu33@dtu.edu.vn | nguyentu33@dtu.edu.vn | 0789120017 |

| 28209028690 | Nguyen Le Gia Han | nguyenlgiahan1@dtu.edu.vn | nguyenlgiahan1@dtu.edu.vn | 0789400358 |

| 28201100757 | Truong Thi My Quyen | truongtmyquyen1@dtu.edu.vn | truongtmyquyen1@dtu.edu.vn | 0768585726 |

| 28219047998 | Nguyen Phuc Hung | hunnguyen23072004@gmail.com | hunnguyen23072004@gmail.com | 0789423799 |

| 28219035703 | Nguyen Phuc Hung | nguyenhung04dn@gmail.com | nguyenhung04dn@gmail.com | 0901993313 |

| Version | Date | Comments | Author |

| --- | --- | --- | --- |

| 1.0 | 10 February 2026 | Initial Release | C2SE.26 |

| 1.1 |  |  |  |

| Feature / Solution | VirtuSpace (Proposed) | Plan 5D | Houzz | Modsy |

| --- | --- | --- | --- | --- |

| Target Population | General consumers(web-focused) | DIY designers homeowners | Homeowners, professionals | Premium customers |

| AI-Based Furniture Recommendation | Automated analysis and personalized suggestions | Manual selection only | Not browsing | Professional curated(human) |

| Room Image Analysis | AI extracts dimensions and style | Manual input required | Not support | Human designers analyze |

| Platform | Web(responsive) | Web+ Mobile app | Mobile app | Web |

| 3D Visualization | Interactive web-based 3D | AR mobile only | 2D images primarily | Static 3d renderings |

| Pricing Model | Freemium/ transction-based | Freemium + premium | Free + Pro subscription | Paid service |

| No. | Name | Description |

| --- | --- | --- |

| 1 | User Authentication & Profile Management | Users can register and log in using email/password. Authenticated users can save design projects, manage preferences, and access order history for personalized shopping experience. |

| 2 | Room Image Upload & AI Analysis | Users upload photographs or floor plans of their rooms. The system uses AI-based image analysis to extract spatial dimensions, architectural features, style characteristics, and layout constraints. |

| 3 | AI-Powered Furniture Recommendation | Based on room analysis and user-defined preferences (style, budget, color scheme), the AI recommendation engine generates a personalized list of suitable furniture items ranked by relevance and spatial compatibility. |

| 4 | Interactive 3D Visualization | Recommended furniture items are automatically positioned in a web-based 3D virtual room environment. Users can explore, rotate, zoom, and interact with the scene in real time to preview complete interior layouts with accurate scale and aesthetics. |

| 5 | Design Customization & Modification | Users can customize the virtual design by adding, removing, replacing, or repositioning furniture items within the 3D environment. Changes are reflected instantly, allowing iterative design exploration until the desired layout is achieved. |

| 6 | E-Commerce Integration & Shopping Cart | Users can browse the product catalog, add selected furniture items from 3D visualizations or product pages to a shopping cart, and complete purchases through integrated online payment gateway in sandbox mode. Order records are stored for tracking and fulfillment. |

| 7 | Design Project Management | Authenticated users can save multiple design projects with associated room data, AI recommendations, and 3D layout configurations. Saved projects can be reloaded, modified, or shared for future reference and purchasing decisions. |

| 8 | Administrative Management Dashboard | Administrators can manage the product catalog (add, edit, delete items), upload and associate 3D models, monitor user accounts and orders, configure AI recommendation parameters, and access system analytics to ensure operational stability and content quality. |

| No. | Quality Attributes | Description |

| --- | --- | --- |

| 1 | Performance | Chatbot responses and screening result generation must be delivered within acceptable response time for real-time interaction. |

| 2 | Security | User data is protected through encryption, secure authentication, and role-based access control for administrative functions. |

| 3 | Usability | The interface is simple, calm, and intuitive, designed to reduce cognitive load for emotionally vulnerable users. |

| 4 | Privacy | User conversations and screening data are handled confidentially and anonymized for analysis purposes. |

| 5 | Reliability | The system operates consistently with minimal downtime to ensure continuous user support. |

| 6 | Maintainability | The system architecture is modular, allowing future improvements or AI model updates without major redesign. |

| Phase | Tasks | Timeline |

| --- | --- | --- |

| Week 1 | Project initiation, finalization of proposal document, requirement clarification, system architecture confirmation | 1 week |

| Week 2–5 | Sprint 1 | 4 weeks |

| Week 6–9 | Sprint 2 | 4 weeks |

| Week 10–13 | Sprint 3 | 4 weeks |

| Week 14 | System testing, bug fixing, performance optimization, security review | 1 week |

| Week 15 | Final deployment (production environment), documentation completion, presentation preparation | 1 week |

| RATING FOR LIKELIHOOD AND SERIOUSNESS FOR EACH RISK | RATING FOR LIKELIHOOD AND SERIOUSNESS FOR EACH RISK |

| --- | --- |

| L | Rated as Low |

| M | Rated as Medium |

| H | Rated as High |

| Risk | Definition | Impact Level | Likelihood | Exposure | Mitigation Strategy |

| --- | --- | --- | --- | --- | --- |

| AI Misinterpretation Risk | AI-generated responses may be misunderstood by users as medical advice | High | Medium | High | Enforce strict prompt constraints, add system disclaimers, and prevent diagnostic or treatment-related outputs |

| Dependence on External AI API | The system relies on OpenAI API availability and stability | Medium | Medium | Medium | Implement fallback messages, error handling, and API usage monitoring |

| Data Privacy & Ethical Risk | Sensitive mental health-related user data may be exposed or misused | High | Low | Medium | Apply secure authentication (JWT), data access control, encryption, and clear privacy policy |

| User Emotional Escalation Risk | Users with severe symptoms may rely solely on the system instead of professional help | High | Medium | High | Display crisis warnings, hotline resources, and non-substitution disclaimers prominently |

| Schedule Delay | Limited academic timeframe may affect feature completeness | Medium | Medium | Medium | Prioritize core MVP features, follow Scrum sprints, and track progress weekly |

| System Misuse Risk | Users may attempt to exploit or misuse the AI chat system | Low | Medium | Low | Implement content moderation rules and logging for abnormal usage |

| Category | Item | Estimated Cost (USD) | Notes |

| --- | --- | --- | --- |

| Software Licenses | Open AI API | $0 | Estimated for OpenAI (free tier initially, then basic plan) |

| Hardware | Development Laptops (5-Existing) | $0 | Developers are using personal laptops |

| Other | Project Management & Design Tools | $0 | Utilizing free versions (Trello, dbdiagram.io, draw.io) Computer Vision Libraries (OpenCV, TensorFlow Lite) |

| Full Name | Role | Salary Rate (USD/hour) |

| --- | --- | --- |

| Nguyen Tu | Scrum Master | $3 |

| Nguyen Quoc Thang | Team Member | $3 |

| Nguyen Le Gia Han | Team Member | $3 |

| Pham Van Dong | Team Member | $3 |

| Truong Thi My Quyen | Team Member | $3 |

| No | Criteria | Price (USD) | Total (USD) |

| --- | --- | --- | --- |

| 1 | Working hours | $3 | $7.320 |

| 2 | Other costs | $0 | $0 |

| Total | Total | Total | $7.320 |

| Description | Amount | Unit |

| --- | --- | --- |

| Number of Members | 5 | Person |

| Number of working hours per day | 4 | Hours |

| The cost per hour per member | 3 | USD |

| The number of working days | 112 | Days |

| Constraint | Constraints Description |

| --- | --- |

| Ethical | VirtuSpace prioritizes ethical AI usage, responsible data handling, and strict user privacy protection. The platform is designed as an interior design support tool, not a replacement for professional design services. AI recommendations are based on objective spatial compatibility and user preferences rather than biased commercial interests. All user-uploaded room images and design data are processed following strict privacy and security standards, with explicit prohibition of unauthorized sharing or commercial exploitation. |

| Social and Global |  |

| Sustainability |  |

| Reliability | All AI-generated recommendations and 3D visualizations are carefully validated to ensure accuracy and consistency. The platform verifies spatial compatibility to prevent unrealistic layout suggestions, maintains accurate product information, and includes clear disclaimers that 3D visualizations are approximations of real-world products. |

| Personalization | VirtuSpace tailors recommendations to each user's unique spatial constraints, aesthetic preferences, budget, and lifestyle needs. The AI engine considers room dimensions, architectural features, design styles, color palettes, and price ranges. Users can provide feedback, and the system adapts future suggestions based on interactions and saved project history. |

| No. | References | Document Information |

| --- | --- | --- |

| 1 | Scrum Model | [1] World Health Organization, Global Guidelines for the Prevention of Surgical Site Infection. Geneva: WHO, 2023. |

| 1 | Scrum Model | [2] R. Smith, J. Doe, and A. Lee, “AI Applications in Wound Care: A Systematic Review,” Journal of Medical Systems, vol. 47, no. 2, pp. 115–127, 2023. |

| 2 | Methodology | [3] C. Jones, “Hybrid Agile-Waterfall Models for Student Projects,” in Proc. IEEE Education Society Conf., 2022, pp. 201–210. |

| 3 | Technical & Tools | [4] TensorFlow, “Beginner’s Guide to Image Classification,” 2024. [Online]. Available: https://www.tensorflow.org/tutorials |

| 3 | Technical & Tools | [5] PyTorch, “Transfer Learning for Image Classification,” 2024. [Online]. Available: https://pytorch.org/tutorials |

| 4 | Standard | https://www.nws.noaa.gov/oh/hrl/developers_docs/General_Software_Standards.pdf |
