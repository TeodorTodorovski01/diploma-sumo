from datetime import datetime
from pathlib import Path
from typing import Mapping, Sequence

from matplotlib.backends.backend_pdf import FigureCanvasPdf
from matplotlib.collections import LineCollection
from matplotlib.colors import Normalize
from matplotlib.figure import Figure
from smart_city import EdgeTrafficMetric

TABLE_MAX_PAGE_HEIGHT = 0.16
# Colors used in every PDF (route, background roads, table and footer text).
ROUTE_COLOR, ROUTE_OUTLINE_COLOR = "#00a651", "#064e3b"
ROAD_COLOR = "#d0d5dd"
HEADER_FILL, CELL_FILL, CELL_EDGE = "#e4e7ec", "#ffffff", "#98a2b3"
NOTE_COLOR = "#475467"
# (panel left edge, title center, metric index in EdgeTrafficMetric, title, colorbar label)
TRAFFIC_PANELS = (
    (0.025, 0.25, 0, "Peak sampled road occupancy", "Occupancy (%)"),
    (0.515, 0.75, 1, "Peak sampled edge waiting time", "Summed waiting time (s)"),
)


def style_table(table, fontsize: float, alpha: float | None = None) -> None:
    """Apply the shared look: grey bold header row, white cells, grey borders."""
    table.auto_set_font_size(False)
    table.set_fontsize(fontsize)
    for (row, _), cell in table.get_celld().items():
        cell.set_facecolor(HEADER_FILL if row == 0 else CELL_FILL)
        cell.set_edgecolor(CELL_EDGE)
        if alpha is not None:
            cell.set_alpha(alpha)
        if row == 0:
            cell.get_text().set_fontweight("bold")


def _draw_traffic_panel(
    figure: Figure,
    axes,
    road_shapes,
    edge_shapes,
    route_shapes,
    traffic_metrics: Mapping[str, EdgeTrafficMetric],
    metric_index: int,
    colorbar_label: str,
) -> None:
    axes.add_collection(LineCollection(
        road_shapes,
        colors=ROAD_COLOR,
        linewidths=0.35,
        zorder=1,
    ))

    measured_shapes = []
    measured_values = []
    for edge_id, values in traffic_metrics.items():
        shape = edge_shapes.get(edge_id)
        value = values[metric_index]
        if shape is not None and len(shape) >= 2 and value > 0:
            measured_shapes.append(shape)
            measured_values.append(value)

    maximum = max(measured_values, default=0.0)
    if maximum > 0:
        heatmap = LineCollection(
            measured_shapes,
            cmap="YlOrRd",
            norm=Normalize(vmin=0.0, vmax=maximum),
            linewidths=1.1,
            zorder=2,
        )
        heatmap.set_array(measured_values)
        axes.add_collection(heatmap)
        colorbar = figure.colorbar(
            heatmap,
            ax=axes,
            orientation="vertical",
            fraction=0.045,
            pad=0.02,
        )
        colorbar.set_label(colorbar_label, fontsize=8)
        colorbar.ax.tick_params(labelsize=7)
    else:
        axes.text(
            0.5,
            0.5,
            "No non-zero traffic samples",
            transform=axes.transAxes,
            ha="center",
            va="center",
            fontsize=10,
            color=NOTE_COLOR,
        )

    axes.add_collection(LineCollection(
        route_shapes,
        colors=ROUTE_OUTLINE_COLOR,
        linewidths=3.4,
        zorder=3,
    ))
    axes.add_collection(LineCollection(
        route_shapes,
        colors=ROUTE_COLOR,
        linewidths=2.2,
        zorder=4,
    ))
    axes.autoscale()
    axes.set_aspect("equal", adjustable="datalim")
    axes.margins(0.015)
    axes.set_axis_off()


def write_route_pdf(
    net,
    traversed_edge_ids: Sequence[str],
    output_path: Path,
    map_name: str,
    parameters: Mapping[str, str],
    traffic_metrics: Mapping[str, EdgeTrafficMetric] | None = None,
) -> Path:
    all_edges = net.getEdges()
    edge_shapes = {edge.getID(): edge.getShape() for edge in all_edges}
    road_shapes = [
        shape for shape in edge_shapes.values() if len(shape) >= 2
    ]
    route_shapes = [
        edge_shapes[edge_id]
        for edge_id in traversed_edge_ids
        if edge_id in edge_shapes and len(edge_shapes[edge_id]) >= 2
    ]
    if not route_shapes:
        raise ValueError("The ambulance route contains no drawable road segments.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    number = 1
    numbered_path = output_path.with_name(
        f"{output_path.stem}-{number}{output_path.suffix}"
    )
    while numbered_path.exists():
        number += 1
        numbered_path = output_path.with_name(
            f"{output_path.stem}-{number}{output_path.suffix}"
        )

    figure = Figure(figsize=(16, 11), facecolor="white")
    FigureCanvasPdf(figure)
    metrics = traffic_metrics or {}
    for left, title_x, metric_index, title, colorbar_label in TRAFFIC_PANELS:
        _draw_traffic_panel(
            figure,
            figure.add_axes((left, 0.28, 0.455, 0.64)),
            road_shapes,
            edge_shapes,
            route_shapes,
            metrics,
            metric_index,
            colorbar_label,
        )
        figure.text(title_x, 0.935, title, ha="center",
                    fontsize=12, fontweight="bold")

    parameter_items = list(parameters.items())
    split_index = (len(parameter_items) + 1) // 2
    left_items = parameter_items[:split_index]
    right_items = parameter_items[split_index:]
    table_rows = [
        [
            *left_item,
            *(right_items[index] if index < len(right_items) else ("", "")),
        ]
        for index, left_item in enumerate(left_items)
    ]
    table_axes = figure.add_axes((0.025, 0.045, 0.95, TABLE_MAX_PAGE_HEIGHT))
    table_axes.set_axis_off()
    table = table_axes.table(
        cellText=table_rows,
        colLabels=("Setting", "Value", "Setting", "Value"),
        colWidths=(0.25, 0.25, 0.25, 0.25),
        bbox=(0, 0, 1, 1),
    )
    table.set_zorder(3)
    style_table(table, 6, alpha=0.94)

    figure.suptitle(
        f"Smart City traffic and ambulance route - {map_name}",
        fontsize=18,
        fontweight="bold",
        y=0.985,
    )
    figure.text(
        0.5,
        0.018,
        f"Green: ambulance route ({len(traversed_edge_ids)} recorded segments)  |  "
        "Heat maps show peak sampled traffic occupancy and waiting  |  "
        "Map data (c) OpenStreetMap contributors",
        ha="center",
        fontsize=8,
        color=NOTE_COLOR,
    )
    figure.savefig(numbered_path, format="pdf")
    figure.clear()
    return numbered_path


def write_runtime_comparison_pdf(
    output_path: Path,
    elapsed_by_map: Mapping[str, float],
    ambulance_trip_times: Mapping[str, str],
    scenario: Mapping[str, str],
) -> Path:
    skopje_seconds = elapsed_by_map["skopje"]
    skopjelite_seconds = elapsed_by_map["skopjelite"]
    saved_seconds = skopje_seconds - skopjelite_seconds
    saved_percent = saved_seconds / skopje_seconds * 100

    output_path.parent.mkdir(parents=True, exist_ok=True)
    figure = Figure(figsize=(11, 8.5), facecolor="white")
    FigureCanvasPdf(figure)
    axes = figure.add_axes((0.08, 0.24, 0.84, 0.48))
    axes.set_axis_off()
    table = axes.table(
        cellText=[
            [
                "Whole-run wall time",
                f"{skopje_seconds:.2f} s",
                f"{skopjelite_seconds:.2f} s",
            ],
            [
                "Ambulance route time",
                ambulance_trip_times["skopje"],
                ambulance_trip_times["skopjelite"],
            ],
            ["Time saved", "-", f"{saved_seconds:.2f} s"],
            ["Time reduction", "-", f"{saved_percent:.1f}%"],
        ],
        colLabels=("Measure", "Skopje", "Skopje Lite"),
        colWidths=(0.44, 0.28, 0.28),
        bbox=(0, 0, 1, 1),
    )
    style_table(table, 12)

    figure.suptitle(
        "Skopje vs Skopje Lite - runtime comparison",
        fontsize=18,
        fontweight="bold",
        y=0.93,
    )
    scenario_text = "  |  ".join(
        f"{name}: {value}" for name, value in scenario.items()
    )
    figure.text(0.5, 0.78, scenario_text, ha="center", fontsize=11)
    figure.text(
        0.5,
        0.12,
        "Both runs used the same scenario settings and seed. "
        "Whole-run time includes route generation, SUMO simulation, "
        "and each run's route PDF generation. Ambulance route time is "
        "simulation time. A negative saving means Skopje Lite took longer.",
        ha="center",
        va="center",
        wrap=True,
        fontsize=10,
        color=NOTE_COLOR,
    )
    figure.text(
        0.5,
        0.045,
        f"Report created: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        ha="center",
        fontsize=9,
        color=NOTE_COLOR,
    )
    figure.savefig(output_path, format="pdf")
    figure.clear()
    return output_path
