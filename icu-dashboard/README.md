# ICU Dashboard Frontend

This is a Next.js 14 application that serves as the frontend for the ICU Vitals Monitoring project. It is designed to visualize live patient data streamed from the backend.

## Technology Stack

-   **Framework**: [Next.js](https://nextjs.org/) 14
-   **Language**: [TypeScript](https://www.typescriptlang.org/)
-   **Styling**: [Tailwind CSS](https://tailwindcss.com/)
-   **UI Components**: [React](https://reactjs.org/)

## Project Structure

-   `components/`: Contains all reusable React components like `Navbar`, `VitalsCard`, etc.
-   `pages/`: Contains the application's pages. `index.tsx` is the main dashboard page.
-   `styles/`: Contains global stylesheets. `globals.css` is used for Tailwind CSS setup.
-   `public/`: Contains static assets like `favicon.ico`.
-   `tailwind.config.js` & `postcss.config.js`: Configuration files for Tailwind CSS.

## Getting Started

Follow these steps to get the frontend development environment running.

### Prerequisites

-   [Node.js](https://nodejs.org/en/) (version 18.x or later)
-   [npm](https://www.npmjs.com/)

### Installation

1.  Navigate to the `icu-dashboard` directory:
    ```bash
    cd icu-dashboard
    ```

2.  Install the required dependencies:
    ```bash
    npm install
    ```

### Running the Development Server

Once the dependencies are installed, you can start the development server:

```bash
npm run dev
```

The application will be available at [http://localhost:3000](http://localhost:3000).

## Available Scripts

-   **`npm run dev`**: Starts the development server with hot-reloading.
-   **`npm run build`**: Creates a production-ready build of the application.
-   **`npm run start`**: Starts the production server (requires a build to be run first).
-   **`npm run lint`**: Runs the Next.js linter to check for code quality issues.

## Connectivity

Currently, the dashboard displays static, hardcoded data in the UI. To make it functional, the following steps are needed:

1.  **WebSocket Connection**: Implement a WebSocket client (e.g., using `useEffect` hook and the `ws` library or native browser WebSocket API) in `pages/index.tsx`.
2.  **State Management**: Use a state management solution (like `useState` or `useReducer`) to store and update the incoming vitals data.
3.  **Data Binding**: Pass the live data from the state to the `VitalsCard` components to update the UI in real-time.
