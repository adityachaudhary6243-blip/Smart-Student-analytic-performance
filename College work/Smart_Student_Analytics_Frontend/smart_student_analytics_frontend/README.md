# EduMetric — Smart Student Performance & Analytics System (Frontend)

A responsive HTML/CSS/JavaScript frontend starter based on the supplied SRS v1.1.

## Run it
1. Extract this folder into your project.
2. Open `index.html` in a browser, or use VS Code Live Server.
3. Choose Student or Teacher / Administrator on the demo login screen.

No build step or npm installation is required.

## Included screens
- Demo login
- Overview dashboard with KPI cards and charts
- Performance analytics
- Student records table and search
- Attendance summary
- G3 regression prediction form
- Reports and downloadable text summary

## Backend connection
The frontend expects the Spring Boot API at `http://localhost:8080` by default.
Change `API_BASE` at the top of `app.js` if needed.

It attempts these SRS endpoints:
- `POST /auth/login`
- `GET /students`
- `POST /students`
- `POST /prediction`

The prediction form sends the UCI feature names:
`G1, G2, studytime, failures, absences, age, Medu, Fedu, traveltime, famrel, freetime, goout, Dalc, Walc, health`.

It can read a prediction response from `predicted_score`, `predictedScore`, `prediction`, or `G3`.
Adjust the request/response mapping in `app.js` if your existing Python ML service uses a different JSON contract.

## Important demo note
Until the backend is connected, the login uses demo mode, the tables and KPI cards show sample data, and the prediction screen uses a clearly labelled illustrative estimate. The illustrative estimate is NOT your trained ML model's output. Do not present demo values as real student records or actual model results.

## SRS alignment
The supplied SRS describes student and teacher/administrator roles, attendance, marks, assignments, performance visualizations, G3 regression prediction on a 0–20 scale, and reports. It specifies Spring Boot, MySQL, and a Python ML service communicating over REST. The UI is a frontend starter; backend authentication, persistence, role authorization, and real predictions must be connected and tested separately.
