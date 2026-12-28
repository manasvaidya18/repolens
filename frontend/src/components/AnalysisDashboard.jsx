
import { useNavigate } from "react-router-dom";

function AnalysisDashboard({ result, metadata, repositoryId }) {
    const navigate = useNavigate();

    if (!result) {
        return null;
    }

    const metrics = result.MetricsAnalyzer;
    const structure = result.CodeStructureAnalyzer;
    const languageData = result.LanguageAnalyzer?.languages || {};

    const dependencyData = result.DependencyAnalyzer || {};
    const ecosystems = dependencyData.ecosystems || {};

    // Code Dependency Graph data
    const graphData = result.CodeDependencyAnalyzer || {};

    const graphNodes = graphData.nodes || [];
    const graphEdges = graphData.edges || [];
    const unresolvedImports = graphData.unresolved_imports || [];

    const pythonFiles = graphData.total_files ??
        graphNodes.filter((node) => node.type === "file").length;

    const internalConnections = graphEdges.filter(
        (edge) => edge.type === "internal"
    ).length;

    const externalDependencies = graphNodes.filter(
        (node) => node.type === "external"
    ).length;

    const externalConnections = graphEdges.filter(
        (edge) => edge.type === "external"
    ).length;

    const ecosystemEntries = Object.entries(ecosystems);

    const dependencyTypes = {
        production: 0,
        development: 0,
        optional: 0,
        peer: 0,
        provided: 0,
        system: 0,
    };

    ecosystemEntries.forEach(([, ecosystem]) => {
        ecosystem.dependencies.forEach((dependency) => {
            if (dependency.type in dependencyTypes) {
                dependencyTypes[dependency.type]++;
            }
        });
    });

    const languages = Object.entries(languageData).sort(
        (a, b) => b[1].percentage - a[1].percentage
    );

    const extensions = Object.entries(
        metrics.extensions
    ).sort(
        (a, b) => b[1].files - a[1].files
    );

    function formatBytes(bytes) {
        if (bytes < 1024) {
            return `${bytes} B`;
        }

        return `${(bytes / 1024).toFixed(2)} KB`;
    }

    function formatDate(date) {
        if (!date) return "N/A";

        return new Date(date).toLocaleString();
    }

    return (
        <div className="analysis-dashboard">

            {metadata && (
                <div className="dashboard-section">
                    <h3>Analysis Information</h3>

                    <div className="analysis-info-grid">
                        <div>
                            <span>Branch</span>
                            <strong>{metadata.branch}</strong>
                        </div>

                        <div>
                            <span>Commit</span>
                            <strong>
                                {metadata.commitSha?.slice(0, 8)}
                            </strong>
                        </div>

                        <div>
                            <span>Analysis Version</span>
                            <strong>{metadata.version}</strong>
                        </div>

                        <div>
                            <span>Created At</span>
                            <strong>
                                {formatDate(metadata.createdAt)}
                            </strong>
                        </div>
                    </div>
                </div>
            )}

            <h2>Repository Overview</h2>

            <div className="summary-grid">

                <div className="summary-card">
                    <h3>Total Files</h3>
                    <p>{metrics.total_files}</p>
                </div>

                <div className="summary-card">
                    <h3>Repository Size</h3>
                    <p>{formatBytes(metrics.total_size_bytes)}</p>
                </div>

                <div className="summary-card">
                    <h3>Total Lines</h3>
                    <p>{structure.total_lines}</p>
                </div>

            </div>

            {/* Code Structure */}

            <div className="dashboard-section">
                <h3>Code Structure</h3>

                <div className="code-stats">
                    <div>
                        <span>Code Lines</span>
                        <strong>{structure.code_lines}</strong>
                    </div>

                    <div>
                        <span>Comment Lines</span>
                        <strong>{structure.comment_lines}</strong>
                    </div>

                    <div>
                        <span>Blank Lines</span>
                        <strong>{structure.blank_lines}</strong>
                    </div>
                </div>

                <div className="code-distribution">
                    <div className="code-distribution-bar">
                        <div
                            className="code-segment code-segment-code"
                            style={{
                                width: structure.total_lines
                                    ? `${(structure.code_lines / structure.total_lines) * 100}%`
                                    : "0%"
                            }}
                        />

                        <div
                            className="code-segment code-segment-comments"
                            style={{
                                width: structure.total_lines
                                    ? `${(structure.comment_lines / structure.total_lines) * 100}%`
                                    : "0%"
                            }}
                        />

                        <div
                            className="code-segment code-segment-blank"
                            style={{
                                width: structure.total_lines
                                    ? `${(structure.blank_lines / structure.total_lines) * 100}%`
                                    : "0%"
                            }}
                        />
                    </div>

                    <div className="code-legend">
                        <span>Code</span>
                        <span>Comments</span>
                        <span>Blank</span>
                    </div>
                </div>
            </div>

            {/* Language Distribution */}

            <div className="dashboard-section">
                <h3>Language Distribution</h3>

                {languages.map(([language, data]) => (
                    <div
                        className="extension-item"
                        key={language}
                    >
                        <div className="extension-info">
                            <strong>{language}</strong>
                            <span>{data.files} files</span>
                            <span>{data.percentage}%</span>
                        </div>

                        <div className="extension-bar">
                            <div
                                className="extension-fill"
                                style={{
                                    width: `${data.percentage}%`
                                }}
                            />
                        </div>

                        <div className="extension-size">
                            {formatBytes(data.size_bytes)}
                        </div>
                    </div>
                ))}
            </div>

            {/* File Distribution */}

            <div className="dashboard-section">
                <h3>File Distribution</h3>

                {extensions.map(([extension, data]) => {
                    const percentage =
                        metrics.total_files > 0
                            ? (data.files / metrics.total_files) * 100
                            : 0;

                    return (
                        <div
                            className="extension-item"
                            key={extension}
                        >
                            <div className="extension-info">
                                <strong>{extension}</strong>
                                <span>{data.files} files</span>
                                <span>{percentage.toFixed(1)}%</span>
                            </div>

                            <div className="extension-bar">
                                <div
                                    className="extension-fill"
                                    style={{
                                        width: `${percentage}%`
                                    }}
                                />
                            </div>

                            <div className="extension-size">
                                {formatBytes(data.size_bytes)}
                            </div>
                        </div>
                    );
                })}
            </div>

            {/* Dependency Analysis */}

            <div className="dashboard-section">
                <h3>Dependency Analysis</h3>

                <div className="summary-grid">

                    <div className="summary-card">
                        <h3>Total Dependencies</h3>
                        <p>{dependencyData.total_dependencies || 0}</p>
                    </div>

                    <div className="summary-card">
                        <h3>Ecosystems</h3>
                        <p>{ecosystemEntries.length}</p>
                    </div>

                </div>

                <div className="dependency-type-grid">

                    {Object.entries(dependencyTypes).map(([type, count]) => (
                        count > 0 && (
                            <div
                                className="dependency-type-card"
                                key={type}
                            >
                                <span>{type}</span>
                                <strong>{count}</strong>
                            </div>
                        )
                    ))}

                </div>

                {ecosystemEntries.map(([ecosystem, data]) => (

                    <div
                        className="dependency-ecosystem"
                        key={ecosystem}
                    >

                        <h4>
                            {ecosystem}
                            <span>{data.total} dependencies</span>
                        </h4>

                        <div className="dependency-list">

                            {data.dependencies.map((dependency, index) => (

                                <div
                                    className="dependency-item"
                                    key={`${dependency.source_file}-${dependency.name}-${index}`}
                                >

                                    <div className="dependency-main">
                                        <strong>{dependency.name}</strong>

                                        <span>
                                            {dependency.version || "Version unspecified"}
                                        </span>
                                    </div>

                                    <div className="dependency-meta">

                                        <span className={`dependency-badge ${dependency.type}`}>
                                            {dependency.type}
                                        </span>

                                        <span className="dependency-source">
                                            {dependency.source_file}
                                        </span>

                                    </div>

                                </div>

                            ))}

                        </div>

                    </div>

                ))}

                {dependencyData.total_dependencies === 0 && (
                    <p>No dependencies found in this repository.</p>
                )}

            </div>

            {/* Code Dependency Analysis */}

            <div className="dashboard-section">
                <h3>Code Dependency Analysis</h3>

                <div className="summary-grid">

                    <div className="summary-card">
                        <h3>Python Files</h3>
                        <p>{pythonFiles}</p>
                    </div>

                    <div className="summary-card">
                        <h3>Internal Connections</h3>
                        <p>{internalConnections}</p>
                    </div>

                    <div className="summary-card">
                        <h3>External Packages</h3>
                        <p>{externalDependencies}</p>
                    </div>

                    <div className="summary-card">
                        <h3>External Connections</h3>
                        <p>{externalConnections}</p>
                    </div>

                    <div className="summary-card">
                        <h3>Unresolved Imports</h3>
                        <p>{unresolvedImports.length}</p>
                    </div>

                </div>

                <button
                    type="button"
                    disabled={!repositoryId}
                    onClick={() => navigate(
                        `/repositories/${repositoryId}/graph`
                    )}
                >
                    View Code Dependency Graph
                </button>

            </div>

        </div>
    );
}

export default AnalysisDashboard;
