
import { Handle, Position } from "@xyflow/react";
import { Folder, Package, FileCode, ChevronDown } from "lucide-react";

function DependencyNode({ data }) {
    const isExternal = data.type === "external";
    const isFile = data.type === "file";
    const isFolder = data.type === "folder";

    return (
        <div
            style={{
                width: 220,
                padding: "12px",
                borderRadius: "8px",
                background: isExternal
                    ? "#fef3c7"
                    : isFile
                        ? "#f0fdf4"
                        : "#e0f2fe",
                border: isExternal
                    ? "1px dashed #d97706"
                    : isFile
                        ? "1px solid #16a34a"
                        : "1px solid #0284c7",
                color: isExternal
                    ? "#92400e"
                    : isFile
                        ? "#166534"
                        : "#075985",
                fontSize: "12px",
            }}
            title={data.fullPath || data.label}
        >
            <Handle
                type="target"
                position={Position.Top}
            />

            <div
                style={{
                    display: "flex",
                    alignItems: "center",
                    gap: "8px",
                    fontWeight: "bold",
                    overflow: "hidden",
                }}
            >
                {isExternal ? (
                    <Package size={16} />
                ) : isFile ? (
                    <FileCode size={16} />
                ) : (
                    <Folder size={16} />
                )}

                <span
                    style={{
                        overflow: "hidden",
                        textOverflow: "ellipsis",
                        whiteSpace: "nowrap",
                    }}
                >
                    {data.label}
                </span>
            </div>

            {isFolder && (
                <div
                    onClick={data.onToggle}
                    style={{
                        marginTop: "8px",
                        cursor: "pointer",
                    }}
                >
                    <div>Python files: {data.fileCount}</div>
                    <div>Internal imports: {data.internalEdges}</div>
                    <div style={{ marginTop: "6px", fontWeight: "bold" }}>
                        Click to expand
                    </div>
                </div>
            )}

            {isFile && (
                <div style={{ marginTop: "8px" }}>
                    <div style={{ opacity: 0.7 }}>
                        Python file
                    </div>

                    <div
                        onClick={() => data.onToggle(data.parentFolder)}
                        style={{
                            marginTop: "8px",
                            display: "flex",
                            alignItems: "center",
                            gap: "5px",
                            cursor: "pointer",
                            fontWeight: "bold",
                        }}
                    >
                        <ChevronDown size={14} />
                        Collapse folder
                    </div>
                </div>
            )}

            <Handle
                type="source"
                position={Position.Bottom}
            />
        </div>
    );
}

export default DependencyNode;
