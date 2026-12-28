
export function buildFolderGraph(graphData) {
    const folderGroups = new Map();
    const nodeToGroup = new Map();

    // Group Python files by their parent directory.
    graphData.nodes.forEach((node) => {
        if (node.type === "file") {
            const parts = node.id.split("/");
            parts.pop();

            const folderPath = parts.length
                ? parts.join("/")
                : "(root)";

            const groupId = `folder:${folderPath}`;

            if (!folderGroups.has(groupId)) {
                folderGroups.set(groupId, {
                    id: groupId,
                    type: "folder",
                    label: folderPath,
                    files: [],
                    internalEdges: 0,
                });
            }

            folderGroups.get(groupId).files.push(node);
            nodeToGroup.set(node.id, groupId);
        } else {
            nodeToGroup.set(node.id, node.id);
        }
    });

    // Create folder and external package nodes.
    const nodes = [
        ...Array.from(folderGroups.values()),
        ...graphData.nodes
            .filter((node) => node.type === "external")
            .map((node) => ({
                ...node,
                label: node.package,
            })),
    ];

    const aggregatedEdges = new Map();

    graphData.edges.forEach((edge) => {
        const source = nodeToGroup.get(edge.source);
        const target = nodeToGroup.get(edge.target);

        if (!source || !target) {
            return;
        }

        // Count imports within the same folder.
        if (source === target) {
            const group = folderGroups.get(source);

            if (group) {
                group.internalEdges += 1;
            }

            return;
        }

        const key = `${source}->${target}`;

        if (!aggregatedEdges.has(key)) {
            aggregatedEdges.set(key, {
                id: key,
                source,
                target,
                originalEdges: [],
            });
        }

        aggregatedEdges.get(key).originalEdges.push(edge);
    });

    const edges = Array.from(aggregatedEdges.values()).map(
        (edge) => ({
            ...edge,
            count: edge.originalEdges.length,
        })
    );

    return {
        nodes,
        edges,
    };
}


export function buildVisibleGraph(graphData, expandedFolders) {
    const folderGraph = buildFolderGraph(graphData);

    const nodeToGroup = new Map();

    folderGraph.nodes.forEach((node) => {
        if (node.type === "folder") {
            node.files.forEach((file) => {
                nodeToGroup.set(file.id, node.id);
            });
        } else {
            nodeToGroup.set(node.id, node.id);
        }
    });

    const visibleNodes = [];

    folderGraph.nodes.forEach((node) => {
        if (node.type === "external") {
            visibleNodes.push(node);
            return;
        }

        if (expandedFolders.has(node.id)) {
            node.files.forEach((file) => {
                visibleNodes.push({
                    ...file,
                    label: file.id.split("/").pop(),
                    fullPath: file.id,
                    parentFolder: node.id,
                });
            });
        } else {
            visibleNodes.push(node);
        }
    });

    const aggregatedEdges = new Map();
    const visibleEdges = [];

    graphData.edges.forEach((edge, index) => {
        const sourceGroup = nodeToGroup.get(edge.source);
        const targetGroup = nodeToGroup.get(edge.target);

        const sourceExpanded = expandedFolders.has(sourceGroup);
        const targetExpanded = expandedFolders.has(targetGroup);

        const source = sourceExpanded ? edge.source : sourceGroup;
        const target = targetExpanded ? edge.target : targetGroup;

        if (!source || !target) {
            return;
        }

        // Hide internal imports while their folder is collapsed.
        if (sourceGroup === targetGroup && !sourceExpanded) {
            return;
        }

        // Aggregate edges when both endpoints are collapsed groups.
        if (!sourceExpanded && !targetExpanded) {
            const key = `${source}->${target}`;

            if (!aggregatedEdges.has(key)) {
                aggregatedEdges.set(key, {
                    id: key,
                    source,
                    target,
                    originalEdges: [],
                });
            }

            aggregatedEdges.get(key).originalEdges.push(edge);
            return;
        }

        // Preserve individual file-level edges, including self-imports.
        visibleEdges.push({
            id: `visible-edge-${index}`,
            source,
            target,
            originalEdge: edge,
            count: 1,
        });
    });

    aggregatedEdges.forEach((edge) => {
        visibleEdges.push({
            ...edge,
            count: edge.originalEdges.length,
        });
    });

    return {
        nodes: visibleNodes,
        edges: visibleEdges,
    };
}
