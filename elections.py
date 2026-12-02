#!/usr/bin/env python3

import numpy as np
import matplotlib.pyplot as plt

# ============================================================
# DATA
# ============================================================

N = 13
labels = ["EM", "MLP", "JLM", "EZ", "VP", "YJ", "JL", "FR", "NDA", "AH", "PP","NA","NUL"]

rng = np.random.default_rng(42)

#first_round = rng.integers(10, 100, size=N)
#second_round = rng.integers(10, 100, size=N)

# Participation
N1 = 35923707
N2 = 35096478

first_round = np.array([9783058,
                        8133828,
                        7712520,
                        2485226,
                        1679001,
                        1627853,
                        1101387,
                         802422,
                         725176,	
                         616478,
                         268904,
                         197094,
                         790760])
second_round = np.zeros(N)
second_round[0] = 18768639 
second_round[1] = 13288686
second_round[-1] = 3039153 + N1 - N2

first_round = first_round/1e6
second_round = second_round/1e6


# Unititialize matrix 
matrix = np.zeros((N, N), dtype=float)
matrix[0,0] = 100.0
matrix[1,1] = 100.0


# Remplissage comme les sondages d'entre 2 tours. Très grossier
matrix[2] = [42,17,0,0,0,0,0,0,0,0,0,0,41]
matrix[3] = [10,73,0,0,0,0,0,0,0,0,0,0,17]
matrix[4] = [53,28,0,0,0,0,0,0,0,0,0,0,29]
matrix[5] = [65, 6,0,0,0,0,0,0,0,0,0,0,29]

# ============================================================
# MATRIX EDITING
# ============================================================

ROW_MAX = 100.0

# Sensitivity sourie
pixels_per_value = 4.0  # 4 pixels = 1 unit


def change_cell(i, j, delta):
    """
    Change matrix[i, j] by delta.

    Constraints:
        0 <= cell <= 100
        sum(row) <= 100

    No redistribution of other cells.
    """

    current = matrix[i, j]

    row_sum = matrix[i].sum()
    remaining_budget = ROW_MAX - row_sum

    if delta > 0:
        delta = min(delta, remaining_budget)

    new_value = np.clip(current + delta, 0, 100)

    matrix[i, j] = new_value


def reset_cell(i, j):
    """Reset one cell to zero."""

    matrix[i, j] = 0.0


# ============================================================
# FIGURE LAYOUT
# ============================================================

fig = plt.figure(figsize=(12, 10))

gs = fig.add_gridspec(
    2, 2,
    width_ratios=[10, 2],
    height_ratios=[2, 10],
    hspace=0.15,
    wspace=0.15
)

ax_top = fig.add_subplot(gs[0, 0])
ax_matrix = fig.add_subplot(gs[1, 0])
ax_right = fig.add_subplot(gs[1, 1])


# ============================================================
# MATRIX
# ============================================================

im = ax_matrix.imshow(
    matrix,
    cmap="viridis",
    vmin=0,
    vmax=100,
    aspect="auto",
    interpolation="nearest"
)

ax_matrix.set_xticks(np.arange(N))
ax_matrix.set_yticks(np.arange(N))

ax_matrix.set_xticklabels(labels)
ax_matrix.set_yticklabels(labels)

#ax_matrix.set_xlabel("Column")
#ax_matrix.set_ylabel("Row")

# Grid between cells
ax_matrix.set_xticks(np.arange(-0.5, N, 1), minor=True)
ax_matrix.set_yticks(np.arange(-0.5, N, 1), minor=True)

ax_matrix.grid(which="minor", color="white", linewidth=1)
ax_matrix.tick_params(which="minor", bottom=False, left=False)

# Cell values
texts = []

for i in range(N):
    row_texts = []

    for j in range(N):
        text = ax_matrix.text(
            j, i,
            "0",
            ha="center",
            va="center",
            color="k",
            fontsize=10,
            fontweight="bold"
        )

        row_texts.append(text)

    texts.append(row_texts)


# ============================================================
# TOP HISTOGRAM -- SECOND ROUND
# ============================================================

x = np.arange(N)
bar_width = 0.35

# Fixed values (blue)
bars_second = ax_top.bar(
    x - bar_width / 2,
    second_round,
    width=bar_width,
    color="tab:blue",
    label="Second tour"
)

# Computed values (orange)
# Placeholder for your calculation
computed_values = np.zeros(N)

bars_computed = ax_top.bar(
    x + bar_width / 2,
    computed_values,
    width=bar_width,
    color="tab:orange",
    label="Modélisé"
)

ax_top.set_xlim(-0.5, N - 0.5)
ax_top.grid()
ax_top.set_xticks(x)
ax_top.set_xticklabels(labels)

ax_top.set_ylabel("Milion de voix")
ax_top.set_title("Second tour 2022/Estimation")
ax_top.legend(loc="upper right", fontsize=8)


# ============================================================
# RIGHT HISTOGRAM -- FIRST ROUND
# ============================================================

y = np.arange(N)

bars_first = ax_right.barh(
    y,
    first_round,
    color="tab:orange"
)

ax_right.set_ylim(N - 0.5, -0.5)
ax_right.grid()
ax_right.set_yticks(y)
ax_right.set_yticklabels(labels)

ax_right.set_xlabel("Milion de voix")
ax_right.set_title("Premier tour 2022")

# Match matrix rows
ax_right.set_ylim(ax_matrix.get_ylim())


# ============================================================
# INTERACTION
# ============================================================

drag_state = None


def update_display():
    # Update matrix image
    im.set_data(matrix)

    # Update matrix labels
    for i in range(N):
        for j in range(N):
            texts[i][j].set_text(f"{matrix[i, j]:.0f}")

    computed_values = matrix.T.dot(first_round)/100.0

    for bar, value in zip(bars_computed, computed_values):
         bar.set_height(value)

    # Dynamically adjust top plot scale
    ymax = max(
        np.max(second_round),
        np.max(computed_values),
        1
    )

    ax_top.set_ylim(0, ymax * 1.15)

    fig.canvas.draw_idle()


def on_press(event):

    global drag_state

    if event.inaxes != ax_matrix:
        return

    if event.xdata is None or event.ydata is None:
        return

    j = int(round(event.xdata))
    i = int(round(event.ydata))

    if not (0 <= i < N and 0 <= j < N):
        return

    # Double-click: reset cell
    if event.dblclick:
        reset_cell(i, j)
        update_display()
        drag_state = None
        return

    # Start dragging
    drag_state = {
        "i": i,
        "j": j,
        "last_y": event.y
    }


def on_motion(event):

    global drag_state

    if drag_state is None:
        return

    if event.inaxes != ax_matrix:
        return

    i = drag_state["i"]
    j = drag_state["j"]

    # Mouse moving upward => positive delta
    dy = event.y - drag_state["last_y"]

    delta = dy / pixels_per_value

    change_cell(i, j, delta)

    # Update reference position for incremental dragging
    drag_state["last_y"] = event.y

    update_display()


def on_release(event):

    global drag_state

    drag_state = None


# Connect mouse events
fig.canvas.mpl_connect("button_press_event", on_press)
fig.canvas.mpl_connect("motion_notify_event", on_motion)
fig.canvas.mpl_connect("button_release_event", on_release)
update_display()

# ============================================================
# DISPLAY
# ============================================================

plt.show()

