
import {
    useMemo,
    useState,
    useCallback,
    useRef,
} from "react";

import {
    buildVisibleGraph,
} from "../utils/graphGrouping";

import DependencyNode from "../components/DependencyNode";

import {
    ReactFlow,
    Background,
    Controls,
    MiniMap,
    MarkerType,
} from "@xyflow/react";

import {
    forceSimulation,
    forceLink,
    forceManyBody,
    forceCenter,
    forceCollide,
} from "d3-force";

import "@xyflow/react/dist/style.css";

const nodeTypes = {
    dependency: DependencyNode,
};

function DependencyGraphPage({ result }) {
    const graphData = result.CodeDependencyAnalyzer;

    const positionCache = useRef(new Map());

    const [expandedFolders, setExpandedFolders] = useState(
        () => new Set()
    );

    const toggleFolder = useCallback((folderId) => {
        setExpandedFolders((previous) => {
            const next = new Set(previous);

            if (next.has(folderId)) {
                next.delete(folderId);
            } else {
                next.add(folderId);
            }

            return next;
        });
    }, []);

    const visibleGraph = useMemo(
        () => buildVisibleGraph(graphData, expandedFolders),
        [graphData, expandedFolders]
    );

    const { nodes, edges } = useMemo(() => {
        const fileOffsets = new Map();

        const simulationNodes = visibleGraph.nodes.map((node) => {
            const cachedPosition = positionCache.current.get(node.id);

            let initialPosition = cachedPosition;

            // Place newly expanded files around their parent folder.
            if (!initialPosition && node.parentFolder) {
                const parentPosition = positionCache.current.get(
                    node.parentFolder
                );

                if (parentPosition) {
                    const index = fileOffsets.get(node.parentFolder) || 0;

                    fileOffsets.set(node.parentFolder, index + 1);

                    const angle = index * 2.399;
                    const radius = 100 + Math.sqrt(index) * 35;

                    initialPosition = {
                        x: parentPosition.x + Math.cos(angle) * radius,
                        y: parentPosition.y + Math.sin(angle) * radius,
                    };
                }
            }

            return {
                id: node.id,
                ...(initialPosition
                    ? {
                        x: initialPosition.x,
                        y: initialPosition.y,
                        ...(cachedPosition
                            ? {
                                fx: cachedPosition.x,
                                fy: cachedPosition.y,
                            }
                            : {}),
                    }
                    : {}),
            };
        });

        const simulationEdges = visibleGraph.edges.map((edge) => ({
            source: edge.source,
            target: edge.target,
        }));

        const simulation = forceSimulation(simulationNodes)
            .force(
                "link",
                forceLink(simulationEdges)
                    .id((node) => node.id)
                    .distance(250)
                    .strength(0.5)
            )
            .force(
                "charge",
                forceManyBody().strength(-1000)
            )
            .force("center", forceCenter(600, 400))
            .force(
                "collision",
                forceCollide(220)
                    .strength(1)
                    .iterations(5)
            );

        simulation.stop();

        for (let i = 0; i < 300; i++) {
            simulation.tick();
        }

        // Save positions for future expansion and collapse operations.
        simulationNodes.forEach((item) => {
            positionCache.current.set(item.id, {
                x: item.x,
                y: item.y,
            });
        });

        const positionMap = new Map(
            simulationNodes.map((item) => [item.id, item])
        );

        const nodes = visibleGraph.nodes.map((node) => {
            const position = positionMap.get(node.id);

            return {
                id: node.id,
                type: "dependency",
                position: {
                    x: position.x,
                    y: position.y,
                },
                data: {
                    label: node.label,
                    fullPath: node.fullPath || node.label,
                    type: node.type,
                    fileCount: node.files?.length || 0,
                    internalEdges: node.internalEdges || 0,
                    parentFolder: node.parentFolder,
                    onToggle: () => toggleFolder(
                        node.type === "file"
                            ? node.parentFolder
                            : node.id
                    ),
                },
            };
        });

        // Identify external dependencies for edge styling.
        const nodeTypeMap = new Map(
            visibleGraph.nodes.map((node) => [node.id, node.type])
        );

        const edges = visibleGraph.edges.map((edge) => {
            const isExternal =
                nodeTypeMap.get(edge.source) === "external" ||
                nodeTypeMap.get(edge.target) === "external";

            const edgeColor = isExternal ? "#d97706" : "#64748b";

            return {
                id: edge.id,
                source: edge.source,
                target: edge.target,
                type: "default",

                label: edge.count > 1
                    ? `${edge.count} imports`
                    : "",

                style: {
                    stroke: edgeColor,
                    strokeWidth: 1.5,
                    strokeDasharray: isExternal ? "6 4" : "none",
                },

                markerEnd: {
                    type: MarkerType.ArrowClosed,
                    color: edgeColor,
                },

                data: {
                    count: edge.count || 1,
                    originalEdges: edge.originalEdges || (
                        edge.originalEdge ? [edge.originalEdge] : []
                    ),
                },
            };
        });

        return { nodes, edges };
    }, [visibleGraph, toggleFolder]);

    return (
        <div>
            <h2>Code Dependency Graph</h2>

            <p>Visible Nodes: {nodes.length}</p>
            <p>Visible Connections: {edges.length}</p>

            <p style={{ fontSize: "13px", color: "#64748b" }}>
                Click a folder to expand or collapse its Python files.
            </p>

            <div style={{ width: "100%", height: "700px" }}>
                <ReactFlow
                    nodes={nodes}
                    edges={edges}
                    nodeTypes={nodeTypes}
                    fitView
                    minZoom={0.1}
                    maxZoom={2}
                >
                    <Background />
                    <Controls />
                    <MiniMap />
                </ReactFlow>
            </div>
        </div>
    );
}

export default DependencyGraphPage;
