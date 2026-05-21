class GraphVisualizer {
    constructor(containerId) {
        this.container = document.getElementById(containerId);
        this.width = 0;
        this.height = 0;
        this.svg = null;
        this.simulation = null;
        this.nodes = [];
        this.edges = [];
        this.showLabels = true;
        this.nodeColorMap = {
            'Person': '#4CAF50',
            'Organization': '#2196F3',
            'Book': '#FF9800',
            'Award': '#E91E63',
            'City': '#9C27B0',
            'Country': '#00BCD4'
        };
    }

    init() {
        this.updateDimensions();
        this.svg = d3.select(this.container)
            .append('svg')
            .attr('width', '100%')
            .attr('height', '100%')
            .call(d3.zoom()
                .scaleExtent([0.1, 4])
                .on('zoom', (event) => {
                    this.g.attr('transform', event.transform);
                })
            );

        this.g = this.svg.append('g');

        window.addEventListener('resize', () => this.updateDimensions());
    }

    updateDimensions() {
        const rect = this.container.getBoundingClientRect();
        this.width = rect.width;
        this.height = rect.height;
    }

    clear() {
        if (this.g) {
            this.g.selectAll('*').remove();
        }
        if (this.simulation) {
            this.simulation.stop();
        }
        this.nodes = [];
        this.edges = [];
    }

    render(subgraph) {
        this.clear();

        if (!subgraph || !subgraph.nodes || subgraph.nodes.length === 0) {
            return;
        }

        this.nodes = JSON.parse(JSON.stringify(subgraph.nodes));
        this.edges = JSON.parse(JSON.stringify(subgraph.edges));

        const nodeMap = {};
        this.nodes.forEach(node => {
            nodeMap[node.id] = node;
        });

        this.edges = this.edges.filter(edge => 
            nodeMap[edge.source] && nodeMap[edge.target]
        );

        this.nodes.forEach(node => {
            node.degree = 0;
        });

        this.edges.forEach(edge => {
            if (nodeMap[edge.source]) nodeMap[edge.source].degree++;
            if (nodeMap[edge.target]) nodeMap[edge.target].degree++;
        });

        this.simulation = d3.forceSimulation(this.nodes)
            .force('link', d3.forceLink(this.edges).id(d => d.id).distance(100))
            .force('charge', d3.forceManyBody().strength(-400))
            .force('center', d3.forceCenter(this.width / 2, this.height / 2))
            .force('collision', d3.forceCollide().radius(40));

        this.renderEdges();
        this.renderNodes();

        this.simulation.on('tick', () => this.tick());

        const initialTransform = d3.zoomIdentity
            .translate(this.width / 4, this.height / 4)
            .scale(0.8);
        this.svg.call(d3.zoom().transform, initialTransform);
    }

    renderEdges() {
        this.edgeGroup = this.g.append('g').attr('class', 'edges');

        this.edgeGroup.selectAll('line')
            .data(this.edges)
            .enter()
            .append('line')
            .attr('class', 'graph-link')
            .attr('stroke', '#cbd5e0')
            .attr('stroke-width', 2);

        this.edgeLabelGroup = this.g.append('g').attr('class', 'edge-labels');

        this.edgeLabelGroup.selectAll('text')
            .data(this.edges)
            .enter()
            .append('text')
            .attr('class', 'link-label')
            .text(d => this.formatRelationship(d.relationship));
    }

    renderNodes() {
        this.nodeGroup = this.g.append('g').attr('class', 'nodes');

        const nodeEnter = this.nodeGroup.selectAll('g')
            .data(this.nodes)
            .enter()
            .append('g')
            .attr('class', 'graph-node')
            .call(this.drag());

        nodeEnter.append('circle')
            .attr('r', d => Math.max(18, 14 + d.degree * 2))
            .attr('fill', d => this.getNodeColor(d))
            .attr('stroke', '#fff')
            .attr('stroke-width', 2);

        nodeEnter.append('text')
            .attr('dy', 0)
            .attr('text-anchor', 'middle')
            .attr('dominant-baseline', 'central')
            .attr('fill', '#fff')
            .attr('font-size', '10px')
            .attr('font-weight', '600')
            .text(d => this.truncateText(d.name, 8));

        nodeEnter.on('mouseover', (event, d) => this.showTooltip(event, d))
                 .on('mouseout', () => this.hideTooltip())
                 .on('click', (event, d) => this.highlightNeighbors(d));
    }

    getNodeColor(node) {
        const label = node.label || 'Node';
        return this.nodeColorMap[label] || '#718096';
    }

    formatRelationship(rel) {
        return rel.replace(/_/g, ' ').toLowerCase();
    }

    truncateText(text, maxLength) {
        if (!text) return '';
        return text.length > maxLength ? text.substring(0, maxLength) + '…' : text;
    }

    tick() {
        this.edgeGroup.selectAll('line')
            .attr('x1', d => d.source.x)
            .attr('y1', d => d.source.y)
            .attr('x2', d => d.target.x)
            .attr('y2', d => d.target.y);

        this.edgeLabelGroup.selectAll('text')
            .attr('x', d => (d.source.x + d.target.x) / 2)
            .attr('y', d => (d.source.y + d.target.y) / 2);

        this.nodeGroup.selectAll('g')
            .attr('transform', d => `translate(${d.x}, ${d.y})`);
    }

    drag() {
        const that = this;
        return d3.drag()
            .on('start', function(event, d) {
                if (!event.active) that.simulation.alphaTarget(0.3).restart();
                d.fx = d.x;
                d.fy = d.y;
            })
            .on('drag', function(event, d) {
                d.fx = event.x;
                d.fy = event.y;
            })
            .on('end', function(event, d) {
                if (!event.active) that.simulation.alphaTarget(0);
                d.fx = null;
                d.fy = null;
            });
    }

    showTooltip(event, d) {
        const tooltip = document.getElementById('tooltip');
        const props = d.properties || {};

        let html = `<div class="tooltip-title">${d.name}</div>`;
        html += `<div class="tooltip-label">标签: ${d.label || 'Node'}</div>`;

        if (props.birth_year) {
            html += `<div>出生年份: ${props.birth_year}</div>`;
        }
        if (props.year) {
            html += `<div>年份: ${props.year}</div>`;
        }
        if (props.description) {
            html += `<div>${this.truncateText(props.description, 50)}</div>`;
        }

        tooltip.innerHTML = html;
        tooltip.classList.remove('hidden');

        const rect = tooltip.getBoundingClientRect();
        let x = event.clientX + 15;
        let y = event.clientY + 15;

        if (x + rect.width > window.innerWidth) {
            x = event.clientX - rect.width - 15;
        }
        if (y + rect.height > window.innerHeight) {
            y = event.clientY - rect.height - 15;
        }

        tooltip.style.left = x + 'px';
        tooltip.style.top = y + 'px';
    }

    hideTooltip() {
        document.getElementById('tooltip').classList.add('hidden');
    }

    highlightNeighbors(node) {
        const connectedNodeIds = new Set([node.id]);
        const connectedEdgeIds = new Set();

        this.edges.forEach(edge => {
            if (edge.source.id === node.id) {
                connectedNodeIds.add(edge.target.id);
                connectedEdgeIds.add(edge.id);
            } else if (edge.target.id === node.id) {
                connectedNodeIds.add(edge.source.id);
                connectedEdgeIds.add(edge.id);
            }
        });

        this.nodeGroup.selectAll('g')
            .classed('dim-node', d => !connectedNodeIds.has(d.id))
            .classed('highlight-node', d => d.id === node.id);

        this.edgeGroup.selectAll('line')
            .classed('dim-link', d => !connectedEdgeIds.has(d.id));
    }

    resetHighlight() {
        this.nodeGroup.selectAll('g')
            .classed('dim-node', false)
            .classed('highlight-node', false);
        this.edgeGroup.selectAll('line')
            .classed('dim-link', false);
    }

    resetZoom() {
        this.svg.call(d3.zoom().transform, d3.zoomIdentity);
    }

    toggleLabels() {
        this.showLabels = !this.showLabels;
        this.nodeGroup.selectAll('text')
            .style('display', this.showLabels ? 'block' : 'none');
        this.edgeLabelGroup.selectAll('text')
            .style('display', this.showLabels ? 'block' : 'none');
    }
}


const API_BASE = 'http://localhost:8000';
const graphViz = new GraphVisualizer('graphContainer');


document.addEventListener('DOMContentLoaded', () => {
    graphViz.init();
    setupEventListeners();
});


function setupEventListeners() {
    document.getElementById('askBtn').addEventListener('click', handleAsk);

    document.getElementById('questionInput').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleAsk();
    });

    document.querySelectorAll('.example-tag').forEach(tag => {
        tag.addEventListener('click', () => {
            document.getElementById('questionInput').value = tag.textContent;
            handleAsk();
        });
    });

    document.getElementById('resetZoomBtn').addEventListener('click', () => {
        graphViz.resetZoom();
    });

    document.getElementById('toggleLabelsBtn').addEventListener('click', () => {
        graphViz.toggleLabels();
    });
}


async function handleAsk() {
    const question = document.getElementById('questionInput').value.trim();
    if (!question) return;

    showLoading();
    hideAllResults();

    try {
        const response = await fetch(`${API_BASE}/ask`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ question })
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || '请求失败');
        }

        const data = await response.json();
        displayResults(data);

        if (data.subgraph && data.subgraph.nodes && data.subgraph.nodes.length > 0) {
            document.getElementById('graphPlaceholder').classList.add('hidden');
            graphViz.render(data.subgraph);
        } else {
            graphViz.clear();
            document.getElementById('graphPlaceholder').classList.remove('hidden');
        }

    } catch (error) {
        showError(error.message);
    } finally {
        hideLoading();
    }
}


function displayResults(data) {
    document.getElementById('queryInfo').classList.remove('hidden');
    document.getElementById('displayQuestion').textContent = data.question;
    document.getElementById('cypherQuery').textContent = data.cypher_query;

    const methodBadge = document.getElementById('conversionMethod');
    methodBadge.textContent = getMethodLabel(data.conversion_method);
    methodBadge.className = 'method-badge ' + data.conversion_method;

    if (data.results && data.results.length > 0) {
        document.getElementById('resultsList').classList.remove('hidden');
        document.getElementById('resultCount').textContent = data.result_count;

        const answersList = document.getElementById('answersList');
        answersList.innerHTML = '';

        data.results.forEach(result => {
            const li = document.createElement('li');
            li.textContent = formatResult(result);
            answersList.appendChild(li);
        });
    } else {
        document.getElementById('placeholder').classList.remove('hidden');
        document.getElementById('placeholder').innerHTML = '<p>📭 查询成功，但没有找到匹配的结果</p>';
    }
}


function formatResult(result) {
    const values = Object.values(result);
    if (values.length === 1) {
        return values[0];
    }
    return values.join(' | ');
}


function getMethodLabel(method) {
    const labels = {
        'multi_hop': '多跳解析',
        'template': '模板匹配',
        'llm': 'LLM 生成'
    };
    return labels[method] || method;
}


function showLoading() {
    document.getElementById('loading').classList.remove('hidden');
}


function hideLoading() {
    document.getElementById('loading').classList.add('hidden');
}


function showError(message) {
    document.getElementById('error').classList.remove('hidden');
    document.getElementById('errorMessage').textContent = message;
}


function hideAllResults() {
    document.getElementById('queryInfo').classList.add('hidden');
    document.getElementById('resultsList').classList.add('hidden');
    document.getElementById('error').classList.add('hidden');
    document.getElementById('placeholder').classList.add('hidden');
    document.getElementById('graphPlaceholder').classList.remove('hidden');
}
