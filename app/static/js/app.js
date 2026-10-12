(function () {
  var container = document.getElementById("graph-network");
  if (!container || typeof vis === "undefined") {
    return;
  }

  var url = container.getAttribute("data-url");
  var emptyEl = document.getElementById("graph-empty");

  fetch(url, {
    credentials: "same-origin",
    headers: { Accept: "application/json" },
  })
    .then(function (response) {
      if (!response.ok) {
        throw new Error("Graph data request failed");
      }
      return response.json();
    })
    .then(function (data) {
      if (data.empty || !data.nodes || data.nodes.length === 0) {
        if (emptyEl) {
          emptyEl.hidden = false;
          if (data.message) {
            emptyEl.textContent = data.message;
          }
        }
        container.classList.add("graph-network--empty");
        return;
      }

      var nodes = new vis.DataSet(
        data.nodes.map(function (node) {
          return {
            id: node.id,
            label: node.label,
            title: node.title,
            color: {
              background: "#e8f4ef",
              border: "#0d6b63",
              highlight: { background: "#d0ebe3", border: "#09554e" },
            },
            font: { color: "#1a2e2c", face: "DM Sans" },
          };
        })
      );

      var edges = new vis.DataSet(
        (data.edges || []).map(function (edge, index) {
          return {
            id: index,
            from: edge.from,
            to: edge.to,
            label: edge.label,
            arrows: "to",
            color: { color: "#4a6360", highlight: "#0d6b63" },
            font: { align: "middle", size: 11, color: "#4a6360" },
          };
        })
      );

      new vis.Network(
        container,
        { nodes: nodes, edges: edges },
        {
          physics: {
            stabilization: { iterations: 120 },
            barnesHut: { gravitationalConstant: -3500, springLength: 140 },
          },
          interaction: { hover: true, tooltipDelay: 120 },
          edges: { smooth: { type: "continuous" } },
        }
      );
    })
    .catch(function () {
      if (emptyEl) {
        emptyEl.hidden = false;
        emptyEl.textContent = "Не удалось загрузить данные графа";
      }
      container.classList.add("graph-network--empty");
    });
})();
