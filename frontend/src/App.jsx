
import { useState, useEffect } from "react";
import { Routes, Route, Navigate } from "react-router-dom";

import AnalysisDashboard from "./components/AnalysisDashboard";
import {
  startAnalysis,
  getAnalysis,
} from "./services/analysisService";
import DependencyGraphPage from "./pages/DependencyGraphPage";
import api from "./services/api";

import RepoInput from "./components/RepoInput";
import ImportRepositoryButton from "./components/ImportRepositoryButton";
import StatusCard from "./components/statusCard";
import LoginForm from "./components/LoginForm";
import RegisterForm from "./components/RegisterForm";

import { STATUS } from "./constants/status";

function App() {
  const [token, setToken] = useState(
    localStorage.getItem("access_token")
  );

  const [isLoginMode, setIsLoginMode] = useState(true);
  const [registerError, setRegisterError] = useState("");
  const [url, setUrl] = useState("");
  const [repositoryId, setRepositoryId] = useState(null);
  const [jobId, setJobId] = useState(null);
  const [analysisResult, setAnalysisResult] = useState(null);
  const [repositories, setRepositories] = useState([]);
  const [analysisMetadata, setAnalysisMetadata] = useState(null);

  const [status, setStatus] = useState(
    STATUS.NOT_STARTED
  );

  const isUrlValid =
    url.startsWith("https://github.com/");

  function handleLogout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");

    setToken(null);
    setRepositoryId(null);
    setJobId(null);
    setAnalysisResult(null);
    setAnalysisMetadata(null);
    setRepositories([]);
    setStatus(STATUS.NOT_STARTED);
    setUrl("");
  }

  useEffect(() => {
    function handleAuthLogout() {
      handleLogout();
    }

    window.addEventListener("auth:logout", handleAuthLogout);

    return () => {
      window.removeEventListener("auth:logout", handleAuthLogout);
    };
  }, []);

  async function loadRepositories() {
    try {
      const response = await api.get("/repositories/");
      setRepositories(response.data);
    } catch (error) {
      console.log(error);
    }
  }

  async function handleLogin(email, password) {
    try {
      const response = await api.post("/token/", {
        email,
        password,
      });

      const data = response.data;

      localStorage.setItem("access_token", data.access);
      localStorage.setItem("refresh_token", data.refresh);

      setToken(data.access);
    } catch (error) {
      console.log(error.response?.data);

      const message =
        error.response?.data?.detail ||
        "Login failed";

      alert(message);
    }
  }

  async function handleRegister(email, username, password) {
    setRegisterError("");

    try {
      const response = await api.post("/auth/register/", {
        email,
        username,
        password,
      });

      console.log(response.data);

      alert(
        "Account created successfully! Please check your email to verify your account."
      );

      setIsLoginMode(true);
    } catch (error) {
      const data = error.response?.data;

      console.log("Registration error:", data);

      if (data && typeof data === "object") {
        const messages = Object.entries(data).flatMap(
          ([field, errors]) => {
            const errorMessages = Array.isArray(errors)
              ? errors
              : [errors];

            return errorMessages.map((message) => {
              const normalized = String(message).toLowerCase();

              if (
                field === "email" &&
                normalized.includes("already exists")
              ) {
                return "This email is already registered. Please log in or use another email.";
              }

              if (
                field === "username" &&
                normalized.includes("already exists")
              ) {
                return "This username is already taken. Please choose another username.";
              }

              return `${field}: ${message}`;
            });
          }
        );

        setRegisterError(
          messages.join(" ") ||
          "Registration failed. Please try again."
        );
      } else {
        setRegisterError(
          "Registration failed. Please try again."
        );
      }
    }
  }

  async function handleImportRepository() {
    try {
      const response = await api.post("/repositories/import/", {
        github_url: url,
      });

      const data = response.data;

      console.log(data);

      setRepositoryId(data.repository.id);

      await loadRepositories();
    } catch (error) {
      console.log(error);
    }
  }

  async function handleStartAnalysis() {
    try {
      const data = await startAnalysis(repositoryId);

      console.log(data);

      setJobId(data.analysis_job.id);
      setStatus(data.analysis_job.status);
      setAnalysisResult(null);
      setAnalysisMetadata(null);
    } catch (error) {
      console.log(error.response?.data);
    }
  }

  useEffect(() => {
    if (token) {
      loadRepositories();
    }
  }, [token]);

  useEffect(() => {
    if (!jobId) {
      return;
    }

    const intervalId = setInterval(async () => {
      try {
        const data = await getAnalysis(jobId);

        console.log("Status:", data.status);

        setStatus(data.status);

        if (data.status === STATUS.COMPLETED) {
          setAnalysisResult(data.result);

          setAnalysisMetadata({
            branch: data.branch,
            commitSha: data.commit_sha,
            version: data.analysis_version,
            createdAt: data.created_at,
          });
        }

        const terminalStates = [
          STATUS.COMPLETED,
          STATUS.FAILED,
        ];

        if (terminalStates.includes(data.status)) {
          clearInterval(intervalId);
        }
      } catch (error) {
        console.log(error);
      }
    }, 3000);

    return () => {
      clearInterval(intervalId);
    };
  }, [jobId]);

  if (!token) {
    return isLoginMode ? (
      <LoginForm
        onLogin={handleLogin}
        switchToRegister={() => {
          setRegisterError("");
          setIsLoginMode(false);
        }}
      />
    ) : (
      <RegisterForm
        onRegister={handleRegister}
        switchToLogin={() => {
          setRegisterError("");
          setIsLoginMode(true);
        }}
        error={registerError}
      />
    );
  }

  return (
    <div className="app">
      <h1 className="title">RepoLens</h1>

      <button onClick={handleLogout}>
        Logout
      </button>

      <Routes>
        <Route
          path="/dashboard"
          element={
            <>
              <RepoInput
                url={url}
                setUrl={setUrl}
              />

              {url && !isUrlValid && (
                <p className="error-message">
                  Please enter a valid GitHub repository URL.
                </p>
              )}

              <ImportRepositoryButton
                onImport={handleImportRepository}
                disabled={!isUrlValid}
              />

              {repositoryId && (
                <>
                  <p>Repository Imported ✓</p>

                  <p>
                    Repository ID: {repositoryId}
                  </p>

                  <button onClick={handleStartAnalysis}>
                    Start Analysis
                  </button>
                </>
              )}

              {jobId && (
                <p>
                  Analysis Job ID: {jobId}
                </p>
              )}

              <h2>My Repositories</h2>

              {repositories.map((repo) => (
                <div key={repo.id}>
                  <p>
                    {repo.github_owner}/{repo.repository_name}
                  </p>
                </div>
              ))}

              <StatusCard status={status} />

              {analysisResult && (
                <AnalysisDashboard
                  result={analysisResult}
                  metadata={analysisMetadata}
                  repositoryId={repositoryId}
                />
              )}
            </>
          }
        />

        <Route
          path="/repositories/:repositoryId/graph"
          element={
            analysisResult ? (
              <DependencyGraphPage result={analysisResult} />
            ) : (
              <Navigate to="/dashboard" replace />
            )
          }
        />

        <Route
          path="*"
          element={<Navigate to="/dashboard" replace />}
        />
      </Routes>
    </div>
  );
}

export default App;
