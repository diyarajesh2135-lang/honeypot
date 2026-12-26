import React, { useEffect, useRef, useState } from 'react';
import cytoscape from 'cytoscape';
import { ZoomIn, ZoomOut, Maximize2, Shield, Info, X, Zap } from 'lucide-react';

export default function GraphCanvas({
  topology,
  honeypotPlacement = [],
  attackPaths = [],
  showAttackPaths = false,
  onNodeSelect,
}) {
  const containerRef = useRef(null);
  const cyRef = useRef(null);
  const [selectedNode, setSelectedNode] = useState(null);
  const [layoutName, setLayoutName] = useState('cose');

  // Initialize and update Cytoscape graph
  useEffect(() => {
    if (!containerRef.current || !topology) return;

    // Convert nodes to Cytoscape format
    const cyNodes = topology.nodes.map((n) => {
      const isHoneypot = honeypotPlacement.includes(n.id);
      return {
        data: {
          id: n.id,
          label: isHoneypot ? `[HP] ${n.label}` : n.label,
          role: n.role,
          degree: n.degree,
          dv: n.d_v,
          isHoneypot: isHoneypot,
        },
        classes: [
          n.role,
          isHoneypot ? 'honeypot' : '',
        ].filter(Boolean).join(' '),
      };
    });

    // Extract attack path edges for quick lookup
    const attackEdgeSet = new Set();
    if (showAttackPaths && attackPaths && attackPaths.length > 0) {
      attackPaths.forEach((path) => {
        const nodes = path.nodes;
        for (let i = 0; i < nodes.length - 1; i++) {
          attackEdgeSet.add(`${nodes[i]}-${nodes[i + 1]}`);
          attackEdgeSet.add(`${nodes[i + 1]}-${nodes[i]}`);
        }
      });
    }

    // Convert edges
    const cyEdges = topology.edges.map((e, idx) => {
      const isAttack = attackEdgeSet.has(`${e.source}-${e.target}`);
      return {
        data: {
          id: `e-${e.source}-${e.target}-${idx}`,
          source: e.source,
          target: e.target,
          isAttack: isAttack,
        },
        classes: isAttack ? 'attack-edge' : '',
      };
    });

    // Create or update Cytoscape instance
    if (cyRef.current) {
      cyRef.current.destroy();
    }

    const cy = cytoscape({
      container: containerRef.current,
      elements: [...cyNodes, ...cyEdges],
      style: [
        // Default node style
        {
          selector: 'node',
          style: {
            'background-color': '#1e293b',
            'border-color': '#38bdf8',
            'border-width': 2,
            'label': 'data(label)',
            'color': '#f8fafc',
            'font-family': 'Inter, sans-serif',
            'font-size': '10px',
            'text-valign': 'bottom',
            'text-margin-y': 5,
            'width': 28,
            'height': 28,
            'transition-property': 'background-color, border-color, border-width, width, height',
            'transition-duration': '0.3s',
          },
        },
        // Entry nodes
        {
          selector: 'node.entry',
          style: {
            'background-color': '#064e3b',
            'border-color': '#10b981',
            'border-width': 3,
            'width': 32,
            'height': 32,
          },
        },
        // Target nodes
        {
          selector: 'node.target',
          style: {
            'background-color': '#4c1d95',
            'border-color': '#8b5cf6',
            'border-width': 3,
            'shape': 'diamond',
            'width': 36,
            'height': 36,
          },
        },
        // Placed Honeypots (Glowing Amber)
        {
          selector: 'node.honeypot',
          style: {
            'background-color': '#d97706',
            'border-color': '#f59e0b',
            'border-width': 4,
            'width': 38,
            'height': 38,
            'shape': 'hexagon',
            'font-weight': 'bold',
            'color': '#fbbf24',
          },
        },
        // Default edge style
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#334155',
            'curve-style': 'bezier',
            'opacity': 0.6,
          },
        },
        // Attack path edges
        {
          selector: 'edge.attack-edge',
          style: {
            'width': 3,
            'line-color': '#ef4444',
            'target-arrow-color': '#ef4444',
            'target-arrow-shape': 'triangle',
            'arrow-scale': 1.2,
            'opacity': 0.95,
            'line-style': 'dashed',
          },
        },
        // Highlighted on click
        {
          selector: 'node:selected',
          style: {
            'border-color': '#ffffff',
            'border-width': 4,
            'box-shadow': '0 0 16px #38bdf8',
          },
        },
      ],
      layout: {
        name: layoutName,
        animate: true,
        animationDuration: 600,
        padding: 40,
        randomize: false,
      },
    });

    // Handle node selection
    cy.on('tap', 'node', (evt) => {
      const node = evt.target;
      const data = node.data();
      const nodeInfo = {
        id: data.id,
        label: data.label,
        role: data.role,
        degree: data.degree,
        dv: data.dv,
        isHoneypot: data.isHoneypot,
      };
      setSelectedNode(nodeInfo);
      if (onNodeSelect) onNodeSelect(nodeInfo);
    });

    cy.on('tap', (evt) => {
      if (evt.target === cy) {
        setSelectedNode(null);
      }
    });

    cyRef.current = cy;

    return () => {
      if (cyRef.current) {
        cyRef.current.destroy();
      }
    };
  }, [topology, honeypotPlacement, showAttackPaths, attackPaths, layoutName]);

  // Layout switcher
  const handleLayoutChange = (newLayout) => {
    setLayoutName(newLayout);
    if (cyRef.current) {
      cyRef.current.layout({ name: newLayout, animate: true, animationDuration: 600, padding: 40 }).run();
    }
  };

  const handleZoomIn = () => {
    if (cyRef.current) cyRef.current.zoom(cyRef.current.zoom() * 1.25);
  };

  const handleZoomOut = () => {
    if (cyRef.current) cyRef.current.zoom(cyRef.current.zoom() * 0.8);
  };

  const handleFit = () => {
    if (cyRef.current) cyRef.current.fit(null, 40);
  };

  return (
    <div className="glass-panel" style={{
      position: 'relative',
      height: '620px',
      overflow: 'hidden',
      display: 'flex',
      flexDirection: 'column',
    }}>
      {/* Canvas Top Bar Controls */}
      <div style={{
        position: 'absolute',
        top: '12px',
        left: '16px',
        right: '16px',
        zIndex: 10,
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center',
        pointerEvents: 'none',
      }}>
        {/* Layout selector */}
        <div style={{ pointerEvents: 'auto', display: 'flex', gap: '6px' }}>
          {['cose', 'concentric', 'circle', 'grid'].map((l) => (
            <button
              key={l}
              type="button"
              className={`btn ${layoutName === l ? 'btn-primary' : 'btn-secondary'}`}
              onClick={() => handleLayoutChange(l)}
              style={{ fontSize: '0.72rem', padding: '4px 10px', textTransform: 'capitalize' }}
            >
              {l}
            </button>
          ))}
        </div>

        {/* Zoom controls */}
        <div style={{ pointerEvents: 'auto', display: 'flex', gap: '6px' }}>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleZoomIn}
            title="Zoom In"
            style={{ padding: '6px 8px' }}
          >
            <ZoomIn size={14} />
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleZoomOut}
            title="Zoom Out"
            style={{ padding: '6px 8px' }}
          >
            <ZoomOut size={14} />
          </button>
          <button
            type="button"
            className="btn btn-secondary"
            onClick={handleFit}
            title="Fit to Canvas"
            style={{ padding: '6px 8px' }}
          >
            <Maximize2 size={14} />
          </button>
        </div>
      </div>

      {/* Main Cytoscape Canvas Container */}
      <div
        ref={containerRef}
        style={{
          width: '100%',
          flex: 1,
          background: 'radial-gradient(circle, #0f172a 10%, #090d16 90%)',
        }}
      />

      {/* Node Inspector Drawer */}
      {selectedNode && (
        <div style={{
          position: 'absolute',
          top: '55px',
          right: '16px',
          zIndex: 20,
          width: '260px',
          background: 'rgba(15, 23, 42, 0.95)',
          backdropFilter: 'blur(12px)',
          border: '1px solid var(--border-active)',
          borderRadius: '10px',
          padding: '14px',
          boxShadow: '0 8px 24px rgba(0,0,0,0.5)',
        }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '10px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <Info size={15} color="var(--accent-sky)" />
              <h4 style={{ fontSize: '0.85rem', color: 'var(--text-primary)' }}>Node Inspector</h4>
            </div>
            <button
              onClick={() => setSelectedNode(null)}
              style={{ background: 'none', border: 'none', color: 'var(--text-muted)', cursor: 'pointer' }}
            >
              <X size={15} />
            </button>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', fontSize: '0.78rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Node Identifier:</span>
              <span className="mono" style={{ color: 'var(--text-primary)', fontWeight: 600 }}>{selectedNode.label}</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Network Role:</span>
              <span className="badge" style={{
                textTransform: 'capitalize',
                background: selectedNode.role === 'entry' ? 'rgba(16, 185, 129, 0.2)' :
                            selectedNode.role === 'target' ? 'rgba(139, 92, 246, 0.2)' : 'rgba(56, 189, 248, 0.1)',
                color: selectedNode.role === 'entry' ? '#34d399' :
                       selectedNode.role === 'target' ? '#c084fc' : '#38bdf8',
                padding: '2px 6px',
                fontSize: '0.7rem'
              }}>
                {selectedNode.role} Node
              </span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Degree Centrality:</span>
              <span className="mono" style={{ color: 'var(--text-primary)' }}>{selectedNode.degree} links</span>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between' }}>
              <span style={{ color: 'var(--text-muted)' }}>Detection Prob (d_v):</span>
              <span className="mono" style={{ color: 'var(--accent-sky)', fontWeight: 700 }}>
                {(selectedNode.dv * 100).toFixed(2)}%
              </span>
            </div>
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              marginTop: '4px',
              paddingTop: '6px',
              borderTop: '1px solid var(--border-subtle)',
            }}>
              <span style={{ color: 'var(--text-muted)' }}>Honeypot Active:</span>
              {selectedNode.isHoneypot ? (
                <span className="badge badge-amber" style={{ padding: '2px 8px', fontSize: '0.7rem' }}>
                  <Shield size={11} />
                  <span>DEPLOYED</span>
                </span>
              ) : (
                <span style={{ color: 'var(--text-dim)', fontSize: '0.72rem' }}>Normal Host</span>
              )}
            </div>
          </div>
        </div>
      )}

      {/* Legend Bar */}
      <div style={{
        padding: '10px 18px',
        background: 'var(--bg-surface-elevated)',
        borderTop: '1px solid var(--border-subtle)',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexWrap: 'wrap',
        gap: '12px',
        fontSize: '0.75rem',
      }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '16px', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#10b981' }} />
            <span style={{ color: 'var(--text-secondary)' }}>Entry Node (Perimeter)</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: '10px', height: '10px', transform: 'rotate(45deg)', background: '#8b5cf6' }} />
            <span style={{ color: 'var(--text-secondary)' }}>Target Asset (Critical)</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: '10px', height: '10px', borderRadius: '50%', background: '#38bdf8' }} />
            <span style={{ color: 'var(--text-secondary)' }}>Host Node</span>
          </div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
            <span style={{ width: '12px', height: '12px', borderRadius: '3px', background: '#f59e0b', boxShadow: '0 0 6px #f59e0b' }} />
            <span style={{ color: '#fbbf24', fontWeight: 600 }}>GA Honeypot Decoy</span>
          </div>
          {showAttackPaths && (
            <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
              <span style={{ width: '16px', height: '2px', background: '#ef4444', display: 'inline-block' }} />
              <span style={{ color: '#f87171' }}>Lateral Movement Vector</span>
            </div>
          )}
        </div>

        <div style={{ color: 'var(--text-muted)', fontSize: '0.7rem' }}>
          {topology ? `${topology.num_nodes} Nodes | ${topology.num_edges} Edges` : 'No graph'}
        </div>
      </div>
    </div>
  );
}
