import React from 'react';
import Plotly from 'plotly.js-dist-min';
import createPlotlyComponent from 'react-plotly.js/factory';

const factory = createPlotlyComponent.default || createPlotlyComponent;
const Plot = factory(Plotly);

const ChartRenderer = ({ config, data }) => {
  if (!config || !data || data.length === 0) {
    return null;
  }

  const { chart_type, title, x_column, y_columns, x_label, y_label } = config;

  // Verify that the specified columns exist in the data
  const firstRow = data[0];
  if (!(x_column in firstRow)) {
    return (
      <div className="p-4 border border-darkBorder bg-darkCard rounded-lg text-sm text-slate-400">
        Could not render chart: Column '{x_column}' not found in query results.
      </div>
    );
  }

  const colors = ['#6366f1', '#06b6d4', '#f43f5e', '#10b981', '#f59e0b'];

  const traces = [];

  if (chart_type === 'pie') {
    // Pie chart trace
    const yCol = y_columns[0];
    traces.push({
      labels: data.map(row => row[x_column]),
      values: data.map(row => Number(row[yCol]) || 0),
      type: 'pie',
      hole: 0.4,
      marker: {
        colors: colors.slice(0, Math.max(5, data.length)),
      },
      textinfo: 'percent+label',
      hoverinfo: 'label+value+percent',
    });
  } else {
    // Bar, Line, Scatter traces
    y_columns.forEach((yCol, index) => {
      if (yCol in firstRow) {
        const trace = {
          x: data.map(row => row[x_column]),
          y: data.map(row => Number(row[yCol]) || 0),
          name: yCol.replace('_', ' ').toUpperCase(),
          marker: {
            color: colors[index % colors.length],
          },
        };

        if (chart_type === 'line' || chart_type === 'area') {
          trace.type = 'scatter';
          trace.mode = 'lines+markers';
          trace.line = { width: 3, shape: 'spline' };
          
          if (chart_type === 'area') {
            trace.fill = 'tozeroy';
            trace.fillcolor = `${colors[index % colors.length]}1f`; // add alpha
          }
        } else {
          trace.type = 'bar';
        }

        traces.push(trace);
      }
    });
  }

  const layout = {
    title: {
      text: title || 'Data Visualization',
      font: { color: '#f8fafc', size: 16, family: 'Inter, sans-serif', weight: 'bold' },
      x: 0.05,
    },
    paper_bgcolor: 'transparent',
    plot_bgcolor: 'transparent',
    font: { color: '#94a3b8', family: 'Inter, sans-serif' },
    margin: { l: 50, r: 20, t: 60, b: 50 },
    showlegend: chart_type !== 'pie' && y_columns.length > 1,
    legend: {
      orientation: 'h',
      x: 0,
      y: -0.2,
      font: { size: 11 },
    },
    xaxis: {
      title: x_label || x_column.replace('_', ' ').toUpperCase(),
      gridcolor: '#1e293b',
      zerolinecolor: '#1e293b',
      tickfont: { size: 10 },
    },
    yaxis: {
      title: y_label || (y_columns[0] ? y_columns[0].replace('_', ' ').toUpperCase() : ''),
      gridcolor: '#1e293b',
      zerolinecolor: '#1e293b',
      tickfont: { size: 10 },
    },
    hovermode: 'closest',
    autosize: true,
  };

  const configOptions = {
    responsive: true,
    displayModeBar: false,
  };

  return (
    <div className="w-full glass-panel p-4 rounded-xl shadow-2xl transition-all duration-300 hover:shadow-indigoPrimary/5">
      <div className="w-full h-80 overflow-hidden">
        <Plot
          data={traces}
          layout={layout}
          config={configOptions}
          style={{ width: '100%', height: '100%' }}
          useResizeHandler={true}
        />
      </div>
    </div>
  );
};

export default ChartRenderer;
