"""Two-dimensional plotting of already computed solution-set geometry."""

import matplotlib.pyplot as plt


def plot_lineqs(
        vertices,
        *,
        title='Solution Set',
        color='gray',
        alpha=0.5,
        s=10,
        size=(15, 15),
        save=False
    ):
    """Draw the ordered vertices of a plain two-dimensional solution set."""

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, title=title)

    x, y = vertices[:, 0], vertices[:, 1]
    ax.fill(x, y, linestyle='-', linewidth=1, color=color, alpha=alpha)
    ax.scatter(x, y, s=s, color='black', alpha=1)

    if save:
        fig.savefig(title + ".png")
    return fig


def plot_intlinincr2(
        vertices,
        *,
        title='Solution Set',
        color='gray',
        alpha=0.5,
        s=10,
        size=(15, 15),
        save=False
    ):
    """Draw the four orthant vertex sets of an interval two-dimensional system."""

    fig = plt.figure(figsize=size)
    ax = fig.add_subplot(111, title=title)

    for v in vertices:
        if len(v) > 0:
            x, y = v[:, 0], v[:, 1]
            ax.fill(x, y, linestyle='-', linewidth=1, color=color, alpha=alpha)
            ax.scatter(x, y, s=s, color='black', alpha=1)

    if save:
        fig.savefig(title + ".png")
    return fig
