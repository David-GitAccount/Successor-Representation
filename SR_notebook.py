# /// script
# requires-python = ">=3.11"
# dependencies = [
#     "marimo",
#     "matplotlib",
#     "numpy",
# ]
# ///
"""La Successor Representation : réutiliser ce qu'on sait quand le but change

Ouvrir      uvx marimo edit --sandbox SR_notebook.py
Présenter   uvx marimo run --sandbox SR_notebook.py
"""

import marimo

__generated_with = "0.26.1"
app = marimo.App(
    width="medium",
    app_title="Successor Representation",
    layout_file="SR_notebook.slides.json",
)


@app.cell(hide_code=True)
def _():
    import marimo as mo
    import numpy as np
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon, Circle, Rectangle

    np.set_printoptions(precision=2, suppress=True, linewidth=130)
    plt.rcParams.update({"figure.dpi": 110, "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    return Circle, Polygon, Rectangle, mo, np, plt


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # La *Successor Representation*, ou comment réutiliser ce qu'on sait quand le but change

    *Notebook pédagogique*

    Robin GETTO (2554097), Pierre VU (2555076), David CHHOA (2554863)
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Introduction

    Un rat a appris par essais et erreurs à rejoindre un fromage dans un labyrinthe. Que se passe-t-il si on change le fromage de place ? Est-ce qu'il doit tout réapprendre ? Et si l'environnement change, par exemple si un couloir est bouché ?

    La réponse dépend de ce que le rat a gardé en mémoire. Nous allons comparer deux agents qui ne retiennent pas la même chose :

    - Q-learning retient un seul nombre par couple $(x,a)$ : la valeur de l'action. La récompense et la dynamique sont mélangées.
    - La Successor Representation (SR) retient pour chaque couple $(x,a)$ combien de fois, en moyenne, le rat passera *ensuite* par chaque case. Mais aussi, à part, la récompense de chaque case.
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Plan

    0. Environnement : le labyrinthe du rat
    1. Q-learning : apprendre la valeur de chaque action
    2. De l'équation de Bellman à la SR : séparer dynamique et récompense
    3. La Successor Representation en pratique : l'apprendre par Temporal Difference et s'en servir pour agir
    4. Après l'entraînement : ce que chaque agent garde en mémoire
    5. Comment les deux méthodes s'adaptent quand l'environnement change
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.Html("<style>#notations table{width:100%}</style><div id='notations'>" + mo.md(r"""
    ## Notations

    | symbole | signification |
    |---|---|
    | $\mathcal X$, $x$, $n=\lvert\mathcal X\rvert$ | espace d'états (les cases du labyrinthe), un état et le nombre d'états |
    | $\mathcal A$, $a$ | actions $\{\uparrow,\rightarrow,\downarrow,\leftarrow\}$ |
    | $\mathcal P(x'\mid x,a)$ | dynamique (probabilité de transition) |
    | $r(x)$ | récompense associée à la case $x$ |
    | $\gamma\in[0,1[$ | facteur d'actualisation |
    | $\pi(a\mid x)$ et $\pi_0$ | une politique et la politique uniforme (= le rat se promène au hasard) |
    | $\mathcal P^\pi$, $r^\pi$ | matrice $n\times n$ de transition sous $\pi$ et vecteur de récompense sous $\pi$ |
    | $V^\pi$, $Q^\pi$ et $V^*$, $Q^*$ | valeur et valeur d'action d'une politique, et optimales |
    | $\mathbf e_x$ | vecteur one-hot qui vaut 1 à la position $x$ et 0 ailleurs |
    | $M^\pi$, $\psi^\pi(x,a)$ | matrice SR d'une politique et SR d'un couple état-action |
    """).text .replace("<table", "<table style='width:100%'") + "</div>")


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 0. Environnement : le labyrinthe du rat
    """))
    return


@app.cell(hide_code=True)
def _():
    env_A = Labyrinthe(fromage="A")
    env_B = env_A.modifie(fromage="B")  # même labyrinthe avec le fromage en B
    return env_A, env_B


@app.cell(hide_code=True)
def _():
    _fig, _ax = plt.subplots(figsize=(5.6, 4.2))
    dessiner_etape(env_A, _ax, )
    _fig.tight_layout()
    mo.hstack([_fig, mo.vstack([mo.md(r"""
    Le labyrinthe est un petit MDP tabulaire avec 32 cases et 4 actions : haut, bas, gauche, droite. Quand le rat se cogne dans un mur il reste sur place.
    """),
        mo.hstack([mo.stat(env_A.n, label="états", bordered=True), mo.stat(env_A.n_actions, label="actions", bordered=True)], widths="equal")])], justify="start", gap=1.5, align="center")
    return


@app.cell(hide_code=True)
def _():
    _fig, _ax = plt.subplots(figsize=(5.6, 4.2))
    dessiner_etape(env_A, _ax, rat=True, mangeoires=True, fromage=True)
    _fig.tight_layout()
    mo.hstack([_fig, mo.vstack([mo.md(r"""
    Il part du milieu du labyrinthe. Il y a deux mangeoires A et B au bout de chaque couloir et le fromage se trouve dans l'une des deux.
    La récompense vaut $r(x)=1$ sur la case du fromage et $0$ ailleurs. Ici, la récompense ne dépend que de l'état.
    """)])], justify="start", gap=1.5, align="center")
    return


@app.cell(hide_code=True)
def _():
    _fig, _ax = plt.subplots(figsize=(5.6, 4.2))
    dessiner_etape(env_A, _ax, rat=True, mangeoires=True, fromage=True, terminales=True)
    _fig.tight_layout()
    mo.hstack([_fig, mo.vstack([mo.md(r"""
    Les deux mangeoires sont des cases terminales. Quand le rat entre dans l'une d'elles, il mange le fromage ou trouve la mangeoire vide, et l'épisode s'arrête. Une case terminale n'a pas de suite et sa valeur est simplement sa récompense.
    """)])], justify="start", gap=1.5, align="center")
    return


@app.cell(hide_code=True)
def _():
    _fig, _axs = plt.subplots(2, 1, figsize=(5.6, 8))
    dessiner_etape(env_A, _axs[0], "Fromage en A (situation de départ)", rat=True, mangeoires=True, fromage=True, terminales=True)
    dessiner_etape(env_B, _axs[1], "Fromage en B (après le changement)", rat=True, mangeoires=True, fromage=True, terminales=True)
    _fig.tight_layout()
    mo.hstack([_fig, mo.vstack([mo.md(r"""
    On a placé deux mangeoires, pour que déplacer le fromage change la récompense $r$ sans changer la dynamique $\mathcal P$. Si seule la mangeoire pleine était terminale, déplacer le fromage changerait aussi l'état terminal, donc $\mathcal P$. Déplacer le fromage ne touche que $r$ et boucher un couloir ne touche que $\mathcal P$.
    """),
        mo.hstack([
            mo.stat("identique" if np.array_equal(env_A.P, env_B.P) else "différente",
                    label="dynamique P", caption="fromage en A ou en B", bordered=True),
            mo.stat("identique" if np.array_equal(env_A.r, env_B.r) else "différente",
                    label="récompense r", caption="fromage en A ou en B", bordered=True),
        ], widths="equal")])], justify="start", gap=1.5, align="center")
    return


@app.cell(hide_code=True)
def _():
    _fig, _ax = plt.subplots(figsize=(5.6, 4.2))
    dessiner_etape(env_A, _ax, rat=True, mangeoires=True, fromage=True, departs=True)
    _fig.tight_layout()
    mo.hstack([_fig, mo.vstack([mo.md(r"""
    Pendant l'apprentissage, chaque épisode commence sur une case libre tirée au hasard (en vert), ce qui garantit que tout le labyrinthe est visité. Par contre, la performance est toujours mesurée depuis la case de départ du rat.
    """)])], justify="start", gap=1.5, align="center")
    return




@app.cell(hide_code=True)
def _(mo, np):
    ACTIONS = ["↑", "→", "↓", "←"]
    DEPLACEMENTS = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # (ligne, colonne) pour chaque action

    # '#' mur, '.' couloir, 'R' départ du rat, 'A' et 'B' mangeoires
    PLAN = [
        "#########",
        "#A.....B#",
        "#.##.##.#",
        "#.#.R.#.#",
        "#.#...#.#",
        "#.#...#.#",
        "#.......#",
        "#########",
    ]

    # couloirs qu'on peut boucher
    PORTES = {
        "passage central (le chemin le plus court)": [(2, 4)],
        "couloir de gauche (chemin de secours vers A)": [(4, 1)],
        "couloir de droite (chemin de secours vers B)": [(4, 7)],
    }


    class Labyrinthe:
        """MDP du rat : états = cases libres, actions haut/bas/gauche/droite, A et B terminales, r = 1 sur le fromage.
        bloques : cases rendues infranchissables"""

        def __init__(self, plan=PLAN, fromage="A", bloques=()):
            self.plan, self.fromage = plan, fromage
            self.bloques_cases = tuple(bloques)
            self.nl, self.nc = len(plan), len(plan[0])
            self.cases = [(i, j) for i in range(self.nl) for j in range(self.nc) if plan[i][j] != "#"]
            self.index = {c: x for x, c in enumerate(self.cases)}  # case (i, j) -> numéro de l'état
            self.n, self.n_actions = len(self.cases), 4
            self.depart = next(x for (i, j), x in self.index.items() if plan[i][j] == "R")
            self.mangeoires = {plan[i][j]: x for (i, j), x in self.index.items() if plan[i][j] in "AB"}
            self.terminal = np.zeros(self.n, dtype=bool)
            self.terminal[list(self.mangeoires.values())] = True
            self.bloques = [self.index[c] for c in self.bloques_cases]
            self.actifs = np.ones(self.n, dtype=bool)
            self.actifs[self.bloques] = False
            self.departs = np.flatnonzero(~self.terminal & self.actifs)  # cases où un épisode peut commencer

            self.r = np.zeros(self.n)
            self.r[self.mangeoires[fromage]] = 1.0

            # suivant[x, a] = case atteinte (sur place contre un mur, une case bloquée ou dans une case terminale)
            self.suivant = np.zeros((self.n, 4), dtype=int)
            for x, (i, j) in enumerate(self.cases):
                for a, (di, dj) in enumerate(DEPLACEMENTS):
                    voisin = (i + di, j + dj)
                    if self.terminal[x] or voisin not in self.index or voisin in self.bloques_cases:
                        self.suivant[x, a] = x
                    else:
                        self.suivant[x, a] = self.index[voisin]

            # P[x, a, x'] = P(x' | x, a), lignes nulles pour les cases terminales
            self.P = np.zeros((self.n, 4, self.n))
            for x in np.flatnonzero(~self.terminal):
                self.P[x, np.arange(4), self.suivant[x]] = 1.0
            self._v_opt = {}

        def pas(self, x, a):
            """un pas : renvoie (case d'arrivée, récompense, épisode fini)"""
            x2 = self.suivant[x, a]
            return x2, self.r[x2], bool(self.terminal[x2])

        def modifie(self, **changements):
            """copie du labyrinthe avec un autre fromage ou d'autres cases bloquées"""
            args = dict(plan=self.plan, fromage=self.fromage, bloques=self.bloques_cases)
            args.update(changements)
            return Labyrinthe(**args)

        def v_opt(self, gamma):
            """V* par itération de la valeur, en cache pour chaque gamma"""
            if gamma not in self._v_opt:
                V = self.r.copy()
                while True:
                    V_new = np.where(self.terminal, self.r, self.r + gamma * (self.P @ V).max(axis=1))
                    if np.abs(V_new - V).max() < 1e-12:
                        break
                    V = V_new
                self._v_opt[gamma] = V_new
            return self._v_opt[gamma]

    mo.show_code()
    return ACTIONS, DEPLACEMENTS, Labyrinthe, PORTES


@app.cell(hide_code=True)
def _(np, valeur_politique):
    def politique_aleatoire(env):
        """pi0 : politique uniforme"""
        return np.full((env.n, env.n_actions), 1 / env.n_actions)

    def politique_gloutonne(Q):
        """politique gloutonne par rapport à Q (égalités partagées)"""
        pi = (Q >= Q.max(axis=1, keepdims=True) - 1e-9).astype(float)
        return pi / pi.sum(axis=1, keepdims=True)

    def performance(env, Q, gamma):
        """V de la politique gloutonne / V* depuis le départ (1 = optimal, 0 = n'atteint jamais le fromage)"""
        V = valeur_politique(env, politique_gloutonne(Q), gamma)
        v_star = env.v_opt(gamma)[env.depart]
        return V[env.depart] / v_star if v_star > 0 else np.nan

    return performance, politique_aleatoire, politique_gloutonne


@app.cell(hide_code=True)
def _(Circle, DEPLACEMENTS, Polygon, Rectangle, np, plt):
    def _icone_fromage(ax, cx, cy):
        s = 0.22
        ax.add_patch(Polygon([(cx - s, cy + 0.7 * s), (cx + s, cy + 0.7 * s), (cx + s, cy - 0.9 * s)], closed=True,
                             fc="#FFD23F", ec="#7a5c00", lw=1.1, zorder=8))
        for dx, dy, rayon in [(0.07, 0.13, 0.045), (-0.035, 0.20, 0.035)]:  # trous
            ax.add_patch(Circle((cx + dx, cy + dy), rayon, fc="#c99a06", ec="none", zorder=9))

    def _icone_rat(ax, cx, cy):
        s = 0.13
        ax.plot([cx - 2.2 * s, cx - 1.2 * s], [cy + 0.6 * s, cy + 0.2 * s], color="#777", lw=1, zorder=8)  # queue
        ax.add_patch(Circle((cx, cy), s * 1.15, fc="#8d8d8d", ec="#444", lw=0.8, zorder=8))  # corps
        for dx in (-0.7, 0.7):  # oreilles
            ax.add_patch(Circle((cx + dx * s, cy - 1.0 * s), 0.55 * s, fc="#d9a0a0", ec="#444", lw=0.6, zorder=9))
        ax.add_patch(Circle((cx + 0.95 * s, cy + 0.15 * s), 0.25 * s, fc="#e8798b", ec="none", zorder=9))  # nez

    def _couleur_texte(rgba):
        """texte blanc sur fond foncé, gris foncé sur fond clair"""
        lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
        return "white" if lum < 0.5 else "#222"

    def _fond(env, ax, titre):
        ax.set_xlim(-0.5, env.nc - 0.5); ax.set_ylim(env.nl - 0.5, -0.5)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_visible(False)
        if titre:
            ax.set_title(titre, fontsize=10, pad=6)
        for i in range(env.nl):
            for j in range(env.nc):
                if env.plan[i][j] == "#":
                    ax.add_patch(Rectangle((j - .5, i - .5), 1, 1, fc="#2b2d42", ec="#2b2d42"))

    def _decor(env, ax, fromage=True, rat=None):
        """cases bloquées, mangeoires, fromage et rat"""
        for (i, j) in env.bloques_cases:
            ax.add_patch(Rectangle((j - .5, i - .5), 1, 1, fc="#b5524a", ec="white", hatch="///", lw=1.2, zorder=7))
        for nom, x in env.mangeoires.items():
            i, j = env.cases[x]
            ax.text(j - 0.36, i - 0.34, nom, fontsize=8, fontweight="bold", ha="center", va="center", zorder=10, color="#333")
            if fromage and nom == env.fromage:
                _icone_fromage(ax, j + 0.10, i - 0.10)
            elif fromage:  # mangeoire vide
                ax.add_patch(Circle((j + 0.10, i - 0.10), 0.17, fill=False, ec="#555", ls="--", lw=1.1, zorder=8))
        if rat is not False:
            i, j = env.cases[env.depart if rat is None else rat]
            _icone_rat(ax, j - 0.30, i - 0.28)

    def dessiner(env, ax, valeurs=None, titre="", cmap="YlGnBu", vmin=None, vmax=None, annoter=True, Q=None, fromage=True, rat=None):
        """colore chaque case selon valeurs, avec Q : flèches des actions gloutonnes"""
        _fond(env, ax, titre)
        cm = plt.get_cmap(cmap)
        if valeurs is not None:
            v = np.asarray(valeurs, dtype=float)
            lo = np.nanmin(v[env.actifs]) if vmin is None else vmin
            hi = np.nanmax(v[env.actifs]) if vmax is None else vmax
            hi = max(hi, lo + 1e-12)
        for x, (i, j) in enumerate(env.cases):
            if not env.actifs[x]:
                continue
            if valeurs is None:
                fc, tc = "#f4f1de", "#222"
            else:
                fc = cm((v[x] - lo) / (hi - lo))
                tc = _couleur_texte(fc)
            ax.add_patch(Rectangle((j - .5, i - .5), 1, 1, fc=fc, ec="white", lw=1.5))
            if valeurs is not None and annoter:
                ax.text(j, i + 0.30, f"{v[x]:.2f}", ha="center", va="center", fontsize=7.5, color=tc, zorder=6)
            # pas de flèche si toutes les actions se valent
            if Q is not None and not env.terminal[x] and Q[x].max() - Q[x].min() > 1e-9:
                for a in np.flatnonzero(Q[x] >= Q[x].max() - 1e-9):
                    di, dj = DEPLACEMENTS[a]
                    ax.annotate("", xy=(j + 0.36 * dj, i - 0.05 + 0.36 * di), xytext=(j - 0.08 * dj, i - 0.05 - 0.08 * di),
                                arrowprops=dict(arrowstyle="-|>", lw=1.4, color="#e63946", shrinkA=0, shrinkB=0), zorder=7)
        _decor(env, ax, fromage, rat)

    def dessiner_Q(env, ax, Q, titre=""):
        """Q-table : 4 triangles par case, colorés selon Q(x, a)"""
        _fond(env, ax, titre)
        cm = plt.get_cmap("YlGnBu")
        q = Q[env.actifs & ~env.terminal]
        lo, hi = q.min(), max(q.max(), q.min() + 1e-12)
        for x, (i, j) in enumerate(env.cases):
            if not env.actifs[x]:
                continue
            if env.terminal[x]:
                ax.add_patch(Rectangle((j - .5, i - .5), 1, 1, fc="#f4f1de", ec="white", lw=1.5))
                continue
            coins = {0: [(j - .5, i - .5), (j + .5, i - .5)], 1: [(j + .5, i - .5), (j + .5, i + .5)],
                     2: [(j + .5, i + .5), (j - .5, i + .5)], 3: [(j - .5, i + .5), (j - .5, i - .5)]}
            centres = {0: (j, i - .31), 1: (j + .31, i), 2: (j, i + .31), 3: (j - .31, i)}
            for a in range(4):
                fc = cm((Q[x, a] - lo) / (hi - lo))
                ax.add_patch(Polygon(coins[a] + [(j, i)], closed=True, fc=fc, ec="white", lw=1.0))
                ax.text(*centres[a], f"{Q[x, a]:.2f}", ha="center", va="center", fontsize=5.8, color=_couleur_texte(fc))
        _decor(env, ax)


    def dessiner_etape(env, ax, titre="", rat=False, mangeoires=False, fromage=False, terminales=False, departs=False):
        """labyrinthe avec seulement les éléments demandés"""
        _fond(env, ax, titre)
        for x, (i, j) in enumerate(env.cases):
            fc = "#f4f1de"
            if departs and x in env.departs:
                fc = "#bfe3c9"
            if terminales and env.terminal[x]:
                fc = "#f2b880"
            ax.add_patch(Rectangle((j - .5, i - .5), 1, 1, fc=fc, ec="white", lw=1.5))
        if mangeoires:
            for nom, x in env.mangeoires.items():
                i, j = env.cases[x]
                ax.text(j - 0.36, i - 0.34, nom, fontsize=8, fontweight="bold", ha="center", va="center", zorder=10, color="#333")
                if fromage and nom == env.fromage:
                    _icone_fromage(ax, j + 0.10, i - 0.10)
                elif fromage:  # mangeoire vide
                    ax.add_patch(Circle((j + 0.10, i - 0.10), 0.17, fill=False, ec="#555", ls="--", lw=1.1, zorder=8))
        if rat:
            i, j = env.cases[env.depart]
            _icone_rat(ax, j - 0.30, i - 0.28)

    return dessiner, dessiner_Q, dessiner_etape


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 1. Q-learning : apprendre la valeur de chaque action
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 1.1 Q-learning en bref

    Q-learning apprend directement $Q^*$ à partir des transitions observées, sans connaître $\mathcal P$ ni $r$. Après chaque transition, il rapproche $Q(X_t,A_t)$ de la cible $R_t+\gamma\max_{a'}Q(X_{t+1},a')$ :

    $$Q(X_t,A_t)\leftarrow Q(X_t,A_t)+\alpha\Big[R_t+\gamma\max_{a'}Q(X_{t+1},a')-Q(X_t,A_t)\Big]$$

    La cible utilise $Q$ lui-même, donc l'information sur la récompense remonte d'un seul pas à la fois. Quand $X_{t+1}$ est une mangeoire on prend $\max_{a'}Q(X_{t+1},a')=r(X_{t+1})$. Le rat explore avec une politique $\varepsilon$-greedy ($\varepsilon=0.2$).

    L'agent a deux méthodes (agir et apprendre) et la même boucle d'interaction servira pour l'agent SR.
    """)
    return


@app.cell(hide_code=True)
def _(mo, np):
    def argmax_alea(q, rng):
        """argmax qui départage les égalités au hasard"""
        return rng.choice(np.flatnonzero(q >= q.max() - 1e-12))


    class AgentQ:
        """Q-learning tabulaire, exploration eps-greedy"""

        def __init__(self, env, gamma=0.9, alpha=0.5, eps=0.2):
            self.gamma, self.alpha, self.eps = gamma, alpha, eps
            self.Q = np.zeros((env.n, env.n_actions))

        def agir(self, x, rng):
            # choix eps-greedy
            if rng.random() < self.eps:
                return rng.integers(4)
            return argmax_alea(self.Q[x], rng)

        def apprendre(self, x, a, R, x2, R2, fini):
            # mise à jour de Q (R : récompense de x, R2 : de x2)
            if fini:
                self.Q[x2] = R2  # case terminale, sa valeur est sa récompense
            cible = R + self.gamma * self.Q[x2].max()
            self.Q[x, a] += self.alpha * (cible - self.Q[x, a])

    mo.show_code()
    return AgentQ, argmax_alea


@app.cell(hide_code=True)
def _(mo):
    T_MAX = 100  # un épisode est coupé après ce nombre de pas


    def interagir(agent, env, n_pas, rng, depart_aleatoire=True, chaque=None, rappel=None, evenement=None):
        """boucle agent-environnement

        depart_aleatoire  départ sur une case libre au hasard, sinon sur la case de départ du rat
        rappel(t)         appelée tous les n pas, avec n = chaque (mesure de performance)
        evenement(t, x)   appelée à la fin d'un épisode dans la case x, True pour s'arrêter
        """
        def nouvel_essai():
            x0 = rng.choice(env.departs) if depart_aleatoire else env.depart
            return x0, env.r[x0], 0

        x, R, t_episode = nouvel_essai()
        for t in range(n_pas):
            if rappel is not None and t % chaque == 0:
                rappel(t)
            a = agent.agir(x, rng)
            x2, R2, fini = env.pas(x, a)
            agent.apprendre(x, a, R, x2, R2, fini)
            t_episode += 1
            if fini and evenement is not None and evenement(t, x2):
                return
            if fini or t_episode >= T_MAX:
                x, R, t_episode = nouvel_essai()
            else:
                x, R = x2, R2
        if rappel is not None and n_pas % chaque == 0:
            rappel(n_pas)

    mo.show_code()
    return T_MAX, interagir


@app.cell
def _():
    gamma, alpha, eps = 0.9, 0.5, 0.2  # réglages par défaut, utilisés dans tout le notebook
    _n_pas, _chaque, _n_seeds = 2500, 50, 10

    _courbes = []
    for _seed in range(_n_seeds):
        _rng = np.random.default_rng(_seed)
        _agent = AgentQ(env_A, gamma, alpha, eps)
        _mesures = []
        interagir(_agent, env_A, _n_pas, _rng, chaque=_chaque,
                  rappel=lambda t: _mesures.append(performance(env_A, _agent.Q, gamma)))
        _courbes.append(_mesures)
    _courbes = np.array(_courbes)
    _t = np.arange(0, _n_pas + 1, _chaque)

    _fig, _ax = plt.subplots(figsize=(9, 4.3))
    for _c in _courbes:
        _ax.plot(_t, _c, color="#d1495b", alpha=.18, lw=1)
    _ax.plot(_t, _courbes.mean(0), color="#d1495b", lw=2.5, label=f"moyenne sur {_n_seeds} seeds")
    _ax.set_xlabel("pas d'interaction"); _ax.set_ylabel("performance (0 à 1)")
    _ax.set_title("Apprentissage de Q-learning avec le fromage en A")
    _ax.legend(loc="lower right"); _ax.grid(alpha=.25)
    _moy = _courbes.mean(0)
    _t90 = f"{_t[np.argmax(_moy >= .9)]} pas" if (_moy >= .9).any() else "jamais"

    _stats = mo.vstack([
        mo.stat(f"{_courbes[:, 0].mean():.2f}", label="performance au départ", caption="rat sans information", bordered=True),
        mo.stat(_t90, label="pour atteindre 90 %", caption=f"courbe moyenne sur {_n_seeds} seeds", bordered=True),
    ])
    mo.vstack([
        mo.md(r"""
    ### 1.2 Q-learning en action
    """),
        mo.md(r"""
    On le lance sur le labyrinthe avec le fromage en A ($\gamma=0.9$, $\alpha=0.5$, $\varepsilon=0.2$). Pour suivre ses progrès on mesure tous les 50 pas la performance de la politique gloutonne de l'agent, définie par $\dfrac{V^{\pi_{\text{glouton}}}(x_{\text{départ}})}{V^*(x_{\text{départ}})}$. Elle vaut $0$ si le rat n'atteint jamais le fromage et $1$ s'il prend un chemin optimal.
    """),
        mo.hstack([_fig, _stats], justify="center", gap=1.5, align="center"),
    ])
    return alpha, eps, gamma


@app.cell(hide_code=True)
def _(AgentQ, alpha, env_A, eps, gamma, interagir, mo, np):
    # un seul apprentissage, copie de Q après chacun des 50 premiers épisodes réussis
    _agent = AgentQ(env_A, gamma, alpha, eps)
    photos_vague = {}

    def _evenement(t, x):
        if env_A.r[x] > 0:  # le rat vient de manger le fromage
            k = len(photos_vague) + 1
            if k <= 50:
                photos_vague[k] = (t, _agent.Q.copy())

    interagir(_agent, env_A, 10000, np.random.default_rng(1), evenement=_evenement)
    ui_vague = mo.ui.slider(1, len(photos_vague), value=1, label="épisodes réussis", show_value=True)
    return photos_vague, ui_vague


@app.cell
def _():
    _t_k, _Q_k = photos_vague[ui_vague.value]
    _fig1, _ax1 = plt.subplots(figsize=(7, 4))
    dessiner(env_A, _ax1, _Q_k.max(axis=1), f"Après {ui_vague.value} épisode(s) réussi(s), t = {_t_k}", Q=_Q_k, vmin=0, vmax=1)

    _etapes = [k for k in (1, 5, 10, 50) if k in photos_vague]
    _fig4, _axs4 = plt.subplots(2, 2, figsize=(9, 5.6))
    for _ax, _k in zip(_axs4.flat, _etapes):
        _t4, _Q4 = photos_vague[_k]
        dessiner(env_A, _ax, _Q4.max(axis=1), f"Après {_k} épisode(s) réussi(s), t = {_t4}", Q=_Q4, vmin=0, vmax=1)

    _onglets = mo.ui.tabs({
        "Curseur": mo.vstack([ui_vague, _fig1]),
        "Quatre instantanés": _fig4,
    })
    mo.vstack([
        mo.md(r"""
    ### 1.2 Q-learning en action
    """),
        mo.hstack([_onglets, mo.vstack([mo.md(r"""
    On affiche la value function $V(x)=\max_aQ(x,a)$ juste après le 1<sup>er</sup>, le 5<sup>e</sup>, le 10<sup>e</sup> et le 50<sup>e</sup> épisode réussi, c'est-à-dire quand le rat atteint le fromage. <br>Les flèches rouges indiquent l'action gloutonne.

    Le curseur permet de choisir le nombre d'épisodes réussis.
    """), mo.md(r"""
    Au début tout vaut $0$ car le rat ne sait rien. Après le premier fromage seule la case voisine de la mangeoire a pris de la valeur parce que c'est la seule transition dont la cible n'était pas nulle. À chaque nouveau passage la valeur remonte d'une case de plus vers le départ.
    """)])], widths=[1.2, 1], gap=1.5, align="start"),
    ])
    return


@app.cell
def _():
    _agent_Q = AgentQ(env_A, gamma, alpha, eps)
    interagir(_agent_Q, env_A, 3000, np.random.default_rng(0))

    _fig, _ax = plt.subplots(figsize=(8.5, 4.6))
    dessiner_Q(env_A, _ax, _agent_Q.Q, "Q-table apprise par Q-learning avec le fromage en A")
    mo.vstack([
        mo.md(r"""
    ### 1.3 Ce que Q-learning a appris
    """),
        mo.hstack([_fig, mo.vstack([
            mo.md(r"""
    Voici la Q-table complète $Q(x,a)$ à la fin de l'apprentissage. Chaque case est découpée en quatre triangles, un par action (haut, bas, gauche, droite), colorés selon la valeur de cette action.
    """),
            mo.md(r"""
    Q-learning a appris la valeur de chaque action pour le fromage A. Cela lui suffit pour agir puisqu'il n'a qu'à lire l'action gloutonne dans chaque case.
    Mais ces 128 nombres mélangent la dynamique $\mathcal P$ qui ne dépend pas du fromage, et la récompense qui en dépend.
    
    **Une fois mélangées dans $Q(x,a)$, on ne peut plus les séparer.**
    """),
        ])], justify="start", gap=1.5, align="start"),
    ])
    return


@app.cell
def _():
    _n1, _n2, _chaque, _n_seeds = 2500, 4000, 50, 10
    _avant, _apres = [], []
    for _seed in range(_n_seeds):
        _rng = np.random.default_rng(_seed)
        _agent = AgentQ(env_A, gamma, alpha, eps)
        _m1, _m2 = [], []
        interagir(_agent, env_A, _n1, _rng, chaque=_chaque, rappel=lambda t: _m1.append(performance(env_A, _agent.Q, gamma)))
        if _seed == 0:
            _Q_avant = _agent.Q.copy()  # Q-table au moment où le fromage bouge
        interagir(_agent, env_B, _n2, _rng, chaque=_chaque, rappel=lambda t: _m2.append(performance(env_B, _agent.Q, gamma)))
        _avant.append(_m1)
        _apres.append(_m2)
    _avant, _apres = np.array(_avant), np.array(_apres)

    _fig, _axs = plt.subplots(1, 2, figsize=(15, 3.9), gridspec_kw={"width_ratios": [1, 1.25]})
    dessiner(env_B, _axs[0], _Q_avant.max(axis=1), "Q-table juste après le déplacement du fromage",
             Q=_Q_avant, vmin=0, vmax=1)
    _t1 = np.arange(0, _n1 + 1, _chaque) - _n1
    _t2 = np.arange(0, _n2 + 1, _chaque)
    for _m, _tt in ((_avant, _t1), (_apres, _t2)):
        _moy, _se = _m.mean(0), _m.std(0, ddof=1) / np.sqrt(_n_seeds)
        _axs[1].plot(_tt, _moy, color="#d1495b", lw=2.5)
        _axs[1].fill_between(_tt, _moy - _se, _moy + _se, color="#d1495b", alpha=.2)
    _axs[1].axvline(0, color="k", ls="--", lw=1)
    _axs[1].text(0, 1.05, "  le fromage passe de A à B", va="top")
    _axs[1].set_xlabel("pas d'interaction (0 = déplacement du fromage)"); _axs[1].set_ylabel("performance (0 à 1)")
    _axs[1].set_title("Réapprentissage de Q-learning"); _axs[1].set_ylim(-0.02, 1.08); _axs[1].grid(alpha=.25)
    _fig.tight_layout()
    _moy2 = _apres.mean(0)
    _t90 = f"{_t2[np.argmax(_moy2 >= .9)]} pas" if (_moy2 >= .9).any() else "jamais"

    mo.vstack([
        mo.md(r"""
    ### 1.4 Et si le fromage bouge ?


    On entraîne le rat pendant 2500 pas avec le fromage en A. Ensuite on déplace le fromage en B, sans changer la dynamique, et on le laisse continuer à apprendre sans le prévenir.
    """),
        _fig,
        mo.hstack([
            mo.stat(f"{_apres[:, 0].mean():.2f}", label="performance juste après", caption="politique gloutonne évaluée avec le fromage en B", bordered=True),
            mo.stat(_t90, label="pour revenir à 90 %", caption=f"courbe moyenne sur {_n_seeds} seeds", bordered=True),
        ], widths="equal"),
        mo.md(r"""
    La Q-table est maintenant fausse partout puisqu'elle dit toujours d'aller vers A. Le rat va tout droit à une mangeoire vide et doit réapprendre presque à partir de zéro. L'information remonte à nouveau case par case, cette fois depuis B.

    Pourtant tout ce que le rat sait sur les déplacements (où mène chaque action et en combien de pas) est toujours valable, puisque seul le fromage a bougé. Le Q-learning ne peut pas en profiter parce qu'il n'a pas gardé cette connaissance à part.

    On aimerait donc retenir séparément où mènent les déplacements et ce que rapporte chaque case, pour n'avoir à changer que la récompense quand le fromage bouge. Pour y arriver, nous allons d'abord faire un détour par la planification, avant de revenir à l'apprentissage.
    """),
    ])
    return


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 2. De l'équation de Bellman à la SR : séparer dynamique et récompense
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 2.1 L'équation de Bellman est un système linéaire

    Pour l'instant, on suppose que le modèle $(\mathcal P, r)$ est connu et on veut seulement calculer la valeur d'une politique $\pi$ fixée.

    On a vu en cours que l'équation de Bellman $V^\pi=r^\pi+\gamma\mathcal P^\pi V^\pi$ est un système linéaire de $n=|\mathcal X|$ équations. On le réarrange :

    $$(\mathbf I-\gamma\mathcal P^\pi)\,V^\pi=r^\pi\quad\Longrightarrow\quad \boxed{V^\pi=(\mathbf I-\gamma\mathcal P^\pi)^{-1}\,r^\pi}$$

    La matrice $\mathbf I-\gamma\mathcal P^\pi$ est toujours inversible car $\gamma<1$ et les valeurs propres de $\mathcal P^\pi$ sont de module au plus $1$.
    
    Dans cette formule le vecteur $r^\pi$ dit ce que rapporte chaque case et décrit donc la tâche. La matrice $(\mathbf I-\gamma\mathcal P^\pi)^{-1}$ ne dépend que de la dynamique $\mathcal P$ et de la politique $\pi$, et elle ne contient aucune récompense. On l'appelle la matrice de représentation successeur (*Successor Representation*, Dayan, 1993)

    $$\boxed{M^\pi:=(\mathbf I-\gamma\mathcal P^\pi)^{-1}} \qquad V^\pi=M^\pi\,r^\pi$$
    """)


@app.cell(hide_code=True)
def _(mo, plt):
    from matplotlib.patches import Circle as _Circle, FancyArrowPatch as _Fleche
    _fig, _ax = plt.subplots(figsize=(6, 2.4))
    _pos = {1: (0, 0), 2: (2.2, 0), 3: (4.4, 0)}
    for _k, (_px, _py) in _pos.items():
        _ax.add_patch(_Circle((_px, _py), 0.38, fc="#f2b880" if _k == 3 else "#e8eef4", ec="#333", lw=1.5, zorder=3))
        _ax.text(_px, _py, f"$x_{_k}$", ha="center", va="center", fontsize=14, zorder=4)
    def _arc(a, b, rad, texte, dy):
        _ax.add_patch(_Fleche(_pos[a], _pos[b], connectionstyle=f"arc3,rad={rad}", arrowstyle="-|>", mutation_scale=16,
                              shrinkA=31, shrinkB=31, lw=1.5, color="#333", zorder=5))
        _ax.text((_pos[a][0] + _pos[b][0]) / 2, dy, texte, ha="center", va="center", fontsize=12)
    _arc(1, 2, -0.45, "1", 0.62)
    _arc(2, 1, -0.45, "1/2", -0.62)
    _arc(2, 3, 0.0, "1/2", 0.2)
    _ax.text(4.4, -0.7, "terminal, $r=1$", ha="center", fontsize=11)
    _ax.set_xlim(-0.6, 5.0); _ax.set_ylim(-1.0, 1.0); _ax.set_aspect("equal"); _ax.axis("off")
    _fig.tight_layout()
    mo.hstack([mo.md(r"""
    ### 2.2 Un exemple à la main avec 3 états

    On prend trois états $x_1,x_2,x_3$. Depuis $x_1$ on va en $x_2$. Depuis $x_2$ on retourne en $x_1$ ou on va en $x_3$ avec une chance sur deux. L'état $x_3$ est terminal et rapporte $1$. On prend $\gamma=0.9$.
    """), _fig], widths=[1, 1.2], align="center")
    return


@app.cell
def _(mo, np):
    _gamma_ex = 0.9
    _P_ex = np.array([[0.0, 1.0, 0.0],   # x1 va en x2
                      [0.5, 0.0, 0.5],   # x2 va en x1 ou en x3
                      [0.0, 0.0, 0.0]])  # x3 est terminal
    _r_ex = np.array([0.0, 0.0, 1.0])

    _M_ex = np.linalg.inv(np.eye(3) - _gamma_ex * _P_ex)
    _V_ex = _M_ex @ _r_ex

    # écart entre M et la somme des gamma^t P^t tronquée à T
    _S, _Pt, _ecarts = np.zeros((3, 3)), np.eye(3), []
    for _T in range(61):
        _S += _gamma_ex ** _T * _Pt
        _Pt = _Pt @ _P_ex
        if _T in (0, 1, 2, 5, 10, 20, 40, 60):
            _ecarts.append((_T, np.abs(_S - _M_ex).max()))

    def _matrice(A):
        lignes = r" \\ ".join(" & ".join(f"{v:.2f}" for v in ligne) for ligne in np.atleast_2d(A))
        return r"\begin{pmatrix}" + lignes + r"\end{pmatrix}"

    mo.vstack([
        mo.md(f"$$M = {_matrice(_M_ex)}\\qquad V = M\\,r = {_matrice(_V_ex[:, None])}$$"),
        mo.md(r"Écart entre $\sum_{t=0}^{T}\gamma^t(\mathcal P^\pi)^t$ et $M$ en fonction de $T$"
              + "\n\n| $T$ | " + " | ".join(str(T) for T, _ in _ecarts) + " |\n|---|" + "---|" * len(_ecarts)
              + "\n| écart | " + " | ".join(f"{e:.0e}" for _, e in _ecarts) + " |"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Prenons la première ligne de $M$, $M(x_1,\cdot)\approx(1{,}68\;\;1{,}51\;\;0{,}68)$.

    - $M(x_1,x_3)\approx0{,}68$ veut dire qu'en partant de $x_1$ le rat atteindra $x_3$ avec une "probabilité actualisée" de $0{,}68$. Il ne peut l'atteindre qu'une fois puisque c'est un état terminal.
    - $M(x_1,x_1)\approx1{,}68$ veut dire qu'il passera par $x_1$ en moyenne $1{,}68$ fois, en comptant le temps $0$ et en pondérant chaque passage par $\gamma^t$.

    On peut donc écrire

    $$M^\pi(x,x')\;=\;\sum_{t\ge0}\gamma^t\,\underbrace{\mathbb P_\pi\big(X_t=x'\mid X_0=x\big)}_{=\,[(\mathcal P^\pi)^t]_{x,x'}}\;=\;\mathbb E_\pi\Big[\sum_{t\ge0}\gamma^t\,\mathbb 1(X_t=x')\;\Big|\;X_0=x\Big]$$

    Les états qu'on visite après $x$ sont ses successeurs, et $M^\pi(x,\cdot)$ dit combien de fois on visitera chacun d'eux : d'où le nom de représentation successeur. $(\mathcal P^\pi)^t$ donne la probabilité d'être en $x'$ après exactement $t$ pas et $\gamma^t$ réduit le poids des visites lointaines.

    - La colonne $x'$ indique pour chaque case de départ à quel point on passera par $x'$.
    - On a toujours $M^\pi(x,x)\ge1$ parce que le temps $0$ compte.
    - La valeur est la somme sur les cases du nombre de visites futures multiplié par ce que rapporte chaque visite
    $$V^\pi(x)=\sum_{x'}M^\pi(x,x')\,r(x')$$
    """)


@app.cell
def _(dessiner, env_A, gamma, mo, plt, politique_aleatoire, sr_exacte):
    pi0 = politique_aleatoire(env_A)
    x0 = env_A.depart
    M0 = sr_exacte(env_A, pi0, gamma)

    _fig, _ax = plt.subplots(figsize=(7, 4.4))
    dessiner(env_A, _ax, M0[x0], "Ligne de $M^{\\pi_0}$ pour la case de départ du rat", cmap="magma_r", fromage=False)
    _fig.tight_layout()
    mo.hstack([mo.md(r"""
    ### 2.3 Sur le labyrinthe

    On calcule $M^{\pi_0}$ pour le rat qui se promène au hasard.
    """), _fig], widths=[1, 1.4], align="center")
    return pi0, x0


@app.cell(hide_code=True)
def _(mo, np):
    def matrice_P_pi(env, pi):
        """P^pi[x, x'] = somme sur a de pi(a|x) P(x'|x, a)"""
        return np.einsum("xa,xay->xy", pi, env.P)

    def valeur_politique(env, pi, gamma):
        """V^pi = (I - gamma P^pi)^-1 r, par système linéaire"""
        return np.linalg.solve(np.eye(env.n) - gamma * matrice_P_pi(env, pi), env.r)

    def sr_exacte(env, pi, gamma):
        """M^pi = (I - gamma P^pi)^-1, sans récompense"""
        return np.linalg.inv(np.eye(env.n) - gamma * matrice_P_pi(env, pi))

    mo.show_code()
    return sr_exacte, valeur_politique


@app.cell(hide_code=True)
def _(env_A, mo):
    # Menus partagés par les cellules interactives
    OPTIONS_CASES = {f"({i}, {j})" + ("  ← départ du rat" if x == env_A.depart else ""): x
                     for x, (i, j) in enumerate(env_A.cases)}
    CASE_DEPART = next(k for k, v in OPTIONS_CASES.items() if v == env_A.depart)

    ui_M_politique = mo.ui.dropdown({"politique uniforme π₀": "alea", "politique optimale (fromage en A)": "opt"},
                                    value="politique uniforme π₀", label="politique π")
    ui_M_gamma = mo.ui.slider(0.5, 0.98, step=0.01, value=0.9, label="γ (actualisation)", show_value=True)
    ui_M_case = mo.ui.dropdown(OPTIONS_CASES, value=CASE_DEPART, label="case de départ x")
    return CASE_DEPART, OPTIONS_CASES, ui_M_case, ui_M_gamma, ui_M_politique


@app.cell
def _(
    dessiner,
    env_A,
    mo,
    plt,
    politique_aleatoire,
    politique_gloutonne,
    sr_exacte,
    ui_M_case,
    ui_M_gamma,
    ui_M_politique,
):
    def _explorer_M(politique, gamma, case):
        env = env_A
        if politique == "alea":
            pi = politique_aleatoire(env)
        else:  # politique optimale, gloutonne par rapport à Q*
            pi = politique_gloutonne(env.r[:, None] + gamma * env.P @ env.v_opt(gamma))
        M = sr_exacte(env, pi, gamma)
        fig, axs = plt.subplots(1, 2, figsize=(9, 2.8))
        dessiner(env, axs[0], M[case], f"Ligne $M(x,\\cdot)$, où va le rat depuis {env.cases[case]}", cmap="magma_r", fromage=False, rat=case)
        dessiner(env, axs[1], M[:, case], f"Colonne $M(\\cdot,x)$, d'où on passe par {env.cases[case]}", cmap="magma_r", fromage=False, rat=False)
        _i, _j = env.cases[case]
        for _a in axs:
            _a.add_patch(plt.Rectangle((_j - .5, _i - .5), 1, 1, fill=False, ec="#00b4d8", lw=3, zorder=12))
        fig.tight_layout()
        return fig

    mo.vstack([
        mo.md(r"""
    Les menus permettent de choisir une case de départ $x$, une politique et une valeur de $\gamma$. Le graphique de gauche montre la ligne $M(x,\cdot)$, c'est-à-dire où ira le rat à partir de $x$. Le graphique de droite montre la colonne $M(\cdot,x)$, c'est-à-dire depuis quelles cases on a des chances de passer par $x$.
    """),
        mo.hstack([ui_M_politique, ui_M_gamma, ui_M_case], justify="center", gap=1, wrap=True),
        _explorer_M(ui_M_politique.value, ui_M_gamma.value, ui_M_case.value),
        mo.md(r"""

    - Avec la politique uniforme la ligne forme un nuage centré sur $x$ qui se diffuse dans les couloirs et que les murs déforment. Avec la politique optimale elle se concentre sur le chemin vers le fromage.
    - Quand on augmente $\gamma$ le nuage s'étale parce qu'on regarde plus loin dans le futur.
    - Si on choisit la case A, (1, 1), le graphique de droite donne exactement $V^\pi$ quand le fromage est en A. Comme $r$ vaut 1 en A et 0 ailleurs, $V^\pi=M\,r$ est simplement la colonne A de $M$.
    """),
    ])


@app.cell
def _(
    dessiner,
    env_A,
    env_B,
    gamma,
    mo,
    np,
    pi0,
    plt,
    sr_exacte,
    valeur_politique,
):
    _M = sr_exacte(env_A, pi0, gamma)  # calculée une seule fois, sans récompense

    _V_A = _M @ env_A.r
    _V_B = _M @ env_B.r  # même M, autre vecteur r

    _fig, _axs = plt.subplots(2, 2, figsize=(8, 4.8))
    dessiner(env_A, _axs[0, 0], env_A.r, "Récompense $r_A$ (tâche A)", cmap="YlOrBr", vmin=0, vmax=1, annoter=False)
    dessiner(env_A, _axs[0, 1], _V_A, "$V^{\\pi_0}_A = M^{\\pi_0}\\,r_A$")
    dessiner(env_B, _axs[1, 0], env_B.r, "Récompense $r_B$ (tâche B)", cmap="YlOrBr", vmin=0, vmax=1, annoter=False)
    dessiner(env_B, _axs[1, 1], _V_B, "$V^{\\pi_0}_B = M^{\\pi_0}\\,r_B$")
    _fig.tight_layout()

    mo.hstack([mo.md(r"""
    ### 2.4 Réutiliser $M^\pi$ quand le fromage bouge

    On calcule $M^{\pi_0}$ une seule fois sans jamais regarder la récompense. Pour obtenir la valeur de $\pi_0$ quand le fromage est en A puis quand il est en B, il suffit de changer le vecteur $r$

    $$V^{\pi_0}_A=M^{\pi_0}\,r_A,\qquad V^{\pi_0}_B=M^{\pi_0}\,r_B $$
    """), _fig], widths=[1, 1.6], align="center")
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Si la récompense change (le fromage bouge) seul le vecteur $r$ change. On recalcule $V^\pi$ avec un produit matrice-vecteur et on garde $M^\pi$ tel quel. Si c'est la dynamique ou la politique qui change, alors $\mathcal P^\pi$ change et il faut recalculer $M^\pi$.

    Mais ce calcul a deux problèmes.

    1. Il faut connaître le modèle $\mathcal P$, ce qui n'est pas le cas en apprentissage par renforcement.
    2. Il évalue une politique $\pi$ fixée. Pour le contrôle, c'est-à-dire pour trouver $\pi^*$, l'équation $V=T^*V$ contient un $\max_a$ et n'est plus linéaire en $V$. On ne peut donc pas se contenter d'inverser une matrice.

    On va donc apprendre $M^\pi$ par TD, à partir des transitions observées, sans connaître $\mathcal P$.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 3. La SR en pratique : l'apprendre par TD et s'en servir pour agir
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.1 L'équation de Bellman de la SR

    On repart de la définition $M^\pi=(\mathbf I-\gamma\mathcal P^\pi)^{-1}$, qui s'écrit $(\mathbf I-\gamma\mathcal P^\pi)M^\pi=\mathbf I$, ce qui donne $M^\pi=\mathbf I+\gamma\mathcal P^\pi M^\pi$. Ligne par ligne, on a

    $$M^\pi(x,\cdot)\;=\;\mathbf e_x^{\top}+\gamma\sum_{x'}\mathcal P^\pi(x'\mid x)\,M^\pi(x',\cdot)$$

    Autrement dit la ligne de $x$ compte la visite de $x$ maintenant, plus $\gamma$ fois la ligne de la case suivante (en moyenne sur cette case).

    C'est la même équation que celle de Bellman pour $V^\pi$ avec deux différences : la récompense scalaire $r(x)$ est remplacée par le vecteur indicateur $\mathbf e_x$ et la valeur scalaire $V(x)$ est remplacée par le vecteur $M(x,\cdot)\in\mathbb R^n$. On peut donc apprendre $M^\pi$ de la même manière qu'on apprend $V^\pi$, avec le TD vu en cours.

    | | TD pour $V^\pi$ | TD pour $M^\pi$ (SR) |
    |---|---|---|
    | ce qui arrive à chaque pas | une récompense scalaire $R_t$ | le vecteur indicateur $\mathbf e_{X_t}$ |
    | ce qu'on estime | $V_t(x)\in\mathbb R$ | $M_t(x,\cdot)\in\mathbb R^n$ |
    | mise à jour | $V(X_t)\leftarrow V(X_t)+\alpha_t\big[R_t+\gamma V(X_{t+1})-V(X_t)\big]$ | $M(X_t,\cdot)\leftarrow M(X_t,\cdot)+\alpha_t\big[\mathbf e_{X_t}+\gamma M(X_{t+1},\cdot)-M(X_t,\cdot)\big]$ |

    La colonne $x'$ de $M^\pi$ est aussi la value function $V^\pi$ du MDP dont la récompense vaudrait 1 sur la case $x'$ et 0 ailleurs. Apprendre la SR revient donc à apprendre en parallèle $n$ fonctions de valeur, une par tâche élémentaire. Comme toute récompense est une combinaison linéaire de ces tâches élémentaires, $r=\sum_{x'}r(x')\,\mathbf e_{x'}$, on retrouve bien $V^\pi=\sum_{x'}r(x')\,M^\pi(\cdot,x')=M^\pi r$.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.2 L'algorithme TD pour la SR

    Entrées : politique $\pi$ à évaluer et pas d'apprentissage $(\alpha_t)_{t\ge1}$

    1. Initialiser $M_1:\mathcal X\to\mathbb R^n$ arbitrairement (ici $M_1=0$)
    2. Initialiser $X_1\sim\rho$
    3. Pour chaque pas $t$ faire
    4. $\quad A_t\sim\pi(\cdot\mid X_t)$
    5. $\quad$ exécuter $A_t$ puis observer $X_{t+1}$
    6. $\quad M_{t+1}(X_t,\cdot)\leftarrow M_t(X_t,\cdot)+\alpha_t\Big[\mathbf e_{X_t}+\gamma\,M_t(X_{t+1},\cdot)-M_t(X_t,\cdot)\Big]$ $\quad$
    7. Fin pour

    La SR s'apprend donc sans aucune récompense. Elle dépend seulement des transitions observées $(X_t,A_t,X_{t+1})$.

    Une case terminale n'a pas de suite. Sa SR vaut simplement $M(x,\cdot)=\mathbf e_x$ et on l'affecte dès qu'on y arrive.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.3 On regarde $\hat M$ se former

    On implémente l'algorithme (fonction td_sr) et on l'applique à la politique uniforme $\pi_0$. Chaque ligne est mise à jour à chaque passage par la case correspondante. On compare avec un pas constant et un pas $\alpha_t(x)$ qui décroît au fil des passages.
    """)


@app.cell(hide_code=True)
def _(T_MAX, mo, np):
    def td_sr(env, pi, gamma=0.9, alpha=0.1, n_pas=20_000, rng=None, instantanes=(), apprend_r=False):
        """TD(0) pour la SR d'une politique fixe pi

        alpha : nombre ou fonction du nombre de mises à jour de la ligne
        renvoie M et {t: copie de M} pour les pas listés dans instantanes (et r_hat si apprend_r=True)
        """
        rng = np.random.default_rng(0) if rng is None else rng
        I = np.eye(env.n)
        M = np.zeros((env.n, env.n))
        r_hat = np.zeros(env.n)
        visites = np.zeros(env.n)  # nombre de mises à jour de chaque ligne
        copies = {}
        x, t_episode = rng.choice(env.departs), 0
        for t in range(n_pas):
            if t in instantanes:
                copies[t] = M.copy()
            a = rng.choice(4, p=pi[x])
            x2, R2, fini = env.pas(x, a)
            if apprend_r:
                r_hat[x2] = R2
            if fini:
                M[x2] = I[x2]  # case terminale, son SR vaut e_x2
            pas_x = alpha(visites[x]) if callable(alpha) else alpha
            visites[x] += 1
            M[x] += pas_x * (I[x] + gamma * M[x2] - M[x])  # ligne 6
            t_episode += 1
            if fini or t_episode >= T_MAX:
                x, t_episode = rng.choice(env.departs), 0
            else:
                x = x2
        copies[n_pas] = M.copy()
        return (M, copies, r_hat) if apprend_r else (M, copies)

    mo.show_code()
    return (td_sr,)


@app.cell
def _(env_A, gamma, np, pi0, plt, sr_exacte, td_sr):
    M_exacte = sr_exacte(env_A, pi0, gamma)  # ce qu'on cherche à apprendre
    n_pas_sr = 40_000
    temps = sorted(set(np.unique(np.logspace(0, np.log10(n_pas_sr), 45).astype(int))) | {0, 100, 1000, 10_000, n_pas_sr})

    _reglages = {
        "pas constant  α = 0.1": 0.1,
        "pas constant  α = 0.02": 0.02,
        # k est le nombre de mises à jour déjà faites sur la ligne x
        "pas décroissant  α_t(x) = max(0.02, 1/(1 + k/10))": lambda k: max(0.02, 1 / (1 + k / 10)),
    }
    _erreurs = {}
    photos_sr = None  # copies du pas décroissant, utilisées dans les figures suivantes
    for _nom, _alpha_sr in _reglages.items():
        _M, _copies = td_sr(env_A, pi0, gamma, _alpha_sr, n_pas_sr, np.random.default_rng(0), instantanes=set(temps))
        _erreurs[_nom] = [np.linalg.norm(_copies[t] - M_exacte) / np.linalg.norm(M_exacte) for t in temps]
        if callable(_alpha_sr):
            photos_sr = _copies

    _fig, _ax = plt.subplots(figsize=(8, 3.6))
    for (_nom, _e), _c in zip(_erreurs.items(), ["#999999", "#bbbbbb", "#00798c"]):
        _ax.plot(temps, _e, label=_nom, lw=2.2 if callable(_reglages[_nom]) else 1.5, color=_c)
    _ax.set_xscale("log"); _ax.set_yscale("log"); _ax.set_xlabel("pas d'interaction (politique uniforme π₀)")
    _ax.set_ylabel(r"erreur relative $\|\hat M-M^{\pi_0}\|_F\,/\,\|M^{\pi_0}\|_F$")
    _ax.set_title("Convergence du TD pour la SR vers $M^{\\pi_0}$")
    _ax.legend(fontsize=8); _ax.grid(alpha=.25, which="both")
    mo.vstack([
        mo.md(r"""
    """),
        _fig,
    ])
    return M_exacte, n_pas_sr, photos_sr, temps


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    La SR apprise converge vers la vraie matrice $M^{\pi_0}$ alors que le rat ne connaît pas $\mathcal P$ et ne voit aucune récompense. Voici comment évolue la ligne du départ au fil du temps avec le pas décroissant.
    """)


@app.cell
def _(M_exacte, dessiner, env_A, n_pas_sr, photos_sr, plt, x0):
    _vmax = M_exacte[x0].max()
    _fig, _axs = plt.subplots(1, 5, figsize=(19, 3.2))
    for _ax, _t in zip(_axs[:4], (100, 1000, 10_000, n_pas_sr)):
        dessiner(env_A, _ax, photos_sr[_t][x0], f"$\\hat M(x_0,\\cdot)$ après {_t:,} pas".replace(",", " "),
                 cmap="magma_r", vmin=0, vmax=_vmax, fromage=False)
    dessiner(env_A, _axs[4], M_exacte[x0], "$M^{\\pi_0}(x_0,\\cdot)$ exacte", cmap="magma_r", vmin=0, vmax=_vmax, fromage=False)
    mo.vstack([
        mo.md(r"""
    """),
        _fig,
    ])


@app.cell(hide_code=True)
def _(CASE_DEPART, OPTIONS_CASES, mo, temps):
    ui_t = mo.ui.slider(steps=[int(t) for t in temps if t > 0], value=1000, label="nombre de pas t", show_value=True)
    ui_t_case = mo.ui.dropdown(OPTIONS_CASES, value=CASE_DEPART, label="case x")
    return ui_t, ui_t_case


@app.cell
def _(M_exacte, dessiner, env_A, mo, np, photos_sr, plt, ui_t, ui_t_case):
    def _montrer_M_appris(t, case):
        vmax = M_exacte[case].max()
        fig, axs = plt.subplots(1, 2, figsize=(11, 3.4))
        dessiner(env_A, axs[0], photos_sr[t][case], f"$\\hat M(x,\\cdot)$ appris après {t} pas", cmap="magma_r", vmin=0, vmax=vmax, fromage=False)
        dessiner(env_A, axs[1], M_exacte[case], "$M^{\\pi_0}(x,\\cdot)$ exacte", cmap="magma_r", vmin=0, vmax=vmax, fromage=False)
        fig.tight_layout()
        erreur = np.linalg.norm(photos_sr[t] - M_exacte) / np.linalg.norm(M_exacte)
        return mo.hstack([fig, mo.stat(f"{erreur:.3f}", label="erreur relative", caption="sur toute la matrice", bordered=True)],
                         justify="start", gap=1.5, align="center")

    mo.vstack([
        mo.md(r"""
    Le curseur du temps montre $\hat M(x,\cdot)$ qui se forme pour la case choisie.
    """),
        mo.vstack([
            mo.hstack([ui_t, ui_t_case], justify="start", gap=2),
            _montrer_M_appris(ui_t.value, ui_t_case.value),
        ]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.4 La récompense est apprise à part

    La SR ne dit rien de ce que rapporte chaque case. La récompense est donc apprise séparément case par case. $\hat r(x)$ est une estimation de ce qu'on reçoit en $x$, obtenue par une moyenne. Comme les récompenses de notre labyrinthe sont déterministes, on garde simplement la dernière valeur observée. On combine ensuite les deux morceaux

    $$\hat V(x)\;=\;\sum_{x'}\hat M(x,x')\,\hat r(x')\;=\;\big(\hat M\hat r\big)(x)$$

    $\hat M$ et $\hat r$ s'apprennent donc séparément. $\hat M$ décrit la dynamique et s'apprend lentement alors que $\hat r$ est local et s'apprend vite.
    """)


@app.cell
def _(dessiner, env_A, gamma, mo, np, pi0, plt, td_sr, valeur_politique):
    _M_hat, _, _r_hat = td_sr(env_A, pi0, gamma, lambda k: max(0.02, 1 / (1 + k / 10)), 40_000,
                              np.random.default_rng(0), apprend_r=True)

    _V_hat = _M_hat @ _r_hat
    _V_vrai = valeur_politique(env_A, pi0, gamma)  # calcul exact avec le modèle

    _fig, _axs = plt.subplots(1, 3, figsize=(16, 3.5))
    dessiner(env_A, _axs[0], _r_hat, "Récompense apprise $\\hat r$", cmap="YlOrBr", vmin=0, vmax=1, annoter=False)
    dessiner(env_A, _axs[1], _V_hat, "$\\hat V=\\hat M\\,\\hat r$ appris", vmin=0, vmax=_V_vrai.max())
    dessiner(env_A, _axs[2], _V_vrai, "$V^{\\pi_0}$ exacte", vmin=0, vmax=_V_vrai.max())
    mo.vstack([
        mo.md(r"""
    """),
        mo.vstack([
            _fig,
            mo.stat(f"{np.abs(_V_hat - _V_vrai).max():.3f}", label="écart maximal entre V̂ et V^π0", bordered=True),
        ]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 3.5 Pour agir il faut la SR des couples état-action

    Pour choisir une action on a besoin des valeurs $Q(x,a)$ et pas seulement de $V(x)$. L'idée est la même en ajoutant l'action dans le conditionnement.
    On définit la SR du couple $(x,a)$ comme le nombre actualisé de visites futures de chaque case quand on fait $a$ en $x$ puis qu'on suit $\pi$

    $$\psi^\pi(x,a)\;=\;\mathbf e_x+\gamma\sum_{x'}\mathcal P(x'\mid x,a)\,M^\pi(x',\cdot)\;\in\mathbb R^n $$

    Comme $Q^\pi(x,a)=r(x)+\gamma\sum_{x'}\mathcal P(x'\mid x,a)V^\pi(x')$ et $V^\pi=M^\pi r$, on obtient

    $$\boxed{Q^\pi(x,a)\;=\;\psi^\pi(x,a)^{\top}\,r}\qquad\text{et}\qquad M^\pi(x,\cdot)=\sum_a\pi(a\mid x)\,\psi^\pi(x,a)$$

    Q-learning stocke un nombre $Q(x,a)$ alors que la SR stocke un vecteur $\psi(x,a)\in\mathbb R^n$ (le profil des visites futures) et obtient $Q$ par un produit scalaire avec $\hat r$. Le TD pour $\psi$ est le même avec l'action en plus, comme SARSA.

    $$\psi(X_t,A_t)\leftarrow\psi(X_t,A_t)+\alpha\Big[\mathbf e_{X_t}+\gamma\sum_{a'}\pi(a'\mid X_{t+1})\,\psi(X_{t+1},a')-\psi(X_t,A_t)\Big]$$

    Il reste à choisir la politique $\pi$ à évaluer puisque la SR en dépend. Pour l'agent SR de ce notebook on prend $\pi=\pi_0$, la politique uniforme. $\psi^{\pi_0}$ est alors une carte de la dynamique du labyrinthe qui ne dépend ni de la récompense ni de la tâche. L'agent agit ensuite de façon gloutonne par rapport à $Q^{\pi_0}=\psi^{\pi_0\top}\hat r$.
    
    C'est une étape de policy improvement à partir de $\pi_0$, comme dans la policy iteration, et cela ne donne pas $Q^*$ en général. Dans notre labyrinthe la politique obtenue est optimale. Une variante consiste à évaluer la politique gloutonne courante plutôt que $\pi_0$.

    Comme $\pi_0$ n'est pas la politique de comportement $\varepsilon$-greedy, l'apprentissage est off-policy. C'est pour cela qu'on utilise l'espérance sous $\pi_0$ dans la cible.
    """)


@app.cell(hide_code=True)
def _(argmax_alea, mo, np):
    class AgentSR:
        """agent SR état-action : Q(x, a) = psi[x, a] · r_hat

        cible="aleatoire"  psi évalue pi0, ne dépend pas de la récompense
        cible="gloutonne"  psi évalue la politique gloutonne courante
        r_connue           r_hat fixé à ce vecteur au lieu d'être appris
        """

        def __init__(self, env, gamma=0.9, alpha=0.5, eps=0.2, cible="aleatoire", r_connue=None):
            self.gamma, self.alpha, self.eps, self.cible = gamma, alpha, eps, cible
            self.e = np.eye(env.n)
            self.psi = np.zeros((env.n, env.n_actions, env.n))
            self.apprend_r = r_connue is None
            self.r_hat = np.zeros(env.n) if r_connue is None else np.array(r_connue, dtype=float)

        @property
        def Q(self):
            return self.psi @ self.r_hat

        def agir(self, x, rng):
            if rng.random() < self.eps:
                return rng.integers(4)
            return argmax_alea(self.psi[x] @ self.r_hat, rng)

        def apprendre(self, x, a, R, x2, R2, fini):
            if self.apprend_r:
                self.r_hat[x2] = R2
            if fini:
                self.psi[x2] = self.e[x2]  # case terminale
            if self.cible == "aleatoire":
                suite = self.psi[x2].mean(axis=0)  # moyenne sur les 4 actions de x2
            else:
                q2 = self.psi[x2] @ self.r_hat
                suite = self.psi[x2, q2 >= q2.max() - 1e-12].mean(axis=0)  # moyenne sur les meilleures actions de x2
            self.psi[x, a] += self.alpha * (self.e[x] + self.gamma * suite - self.psi[x, a])

    mo.show_code()
    return (AgentSR,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Les deux agents ont la même interface (agir, apprendre, Q) et utilisent donc la même boucle interagir. Ce qui change c'est ce qu'ils gardent en mémoire. AgentQ stocke un nombre Q[x, a] et sa cible de TD est le scalaire $R_t+\gamma\max_{a'}Q(X_{t+1},a')$, dans lequel la récompense est mélangée au reste.
    AgentSR stocke un vecteur psi[x, a, :] de taille $n$ et la table r_hat. Sa cible est le vecteur $\mathbf e_{X_t}+\gamma\,\mathbb E_{a'\sim\pi_0}\,\psi(X_{t+1},a')$ et il calcule la valeur d'un couple avec $Q(x,a)=\psi(x,a)^\top\hat r$.

    Si on donne à la SR la bonne récompense $r$ dès le départ et qu'on lui fait évaluer la politique gloutonne au lieu de $\pi_0$, l'agent SR devient exactement Q-learning. En prenant le produit scalaire de la règle sur $\psi$ avec $r$ on retrouve la règle sur $Q$ ligne pour ligne. On le vérifie numériquement avec les mêmes tirages aléatoires.
    """)


@app.cell
def _(AgentQ, AgentSR, alpha, env_A, eps, gamma, interagir, mo, np):
    _q = AgentQ(env_A, gamma, alpha, eps)
    _sr = AgentSR(env_A, gamma, alpha, eps, cible="gloutonne", r_connue=env_A.r)

    # même seed, donc mêmes tirages pour les deux agents
    interagir(_q, env_A, 3000, np.random.default_rng(3))
    interagir(_sr, env_A, 3000, np.random.default_rng(3))
    mo.stat(f"{np.abs(_q.Q - _sr.Q).max():.1e}", label="écart maximal entre la Q-table de Q-learning et ψ·r de la SR",
            caption="3000 pas, mêmes tirages aléatoires", bordered=True)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Quand la récompense est fixe et connue, écrire $Q=\psi^\top r$ ne change donc rien à l'apprentissage. La SR est simplement Q-learning écrit avec des vecteurs et elle ne peut pas apprendre plus vite sur la tâche de départ. Son intérêt n'apparaît que quand $r$ change, parce qu'alors $\psi$ reste valable et on n'a qu'à corriger $\hat r$.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 4. Après l'entraînement : ce que chaque agent garde en mémoire
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.1 Le protocole, inspiré de Momennejad et al., 2017 et Russek et al., 2017

    On suit la logique de ces deux articles : l'agent apprend une tâche puis on change un seul ingrédient, et on regarde avec combien de nouvelle expérience il s'adapte.

    D'après eux, quand la récompense change, la SR devrait s'adapter vite (il suffit de changer $\hat r$) et Q-learning lentement. Quand les transitions changent, la SR devrait être lente elle aussi, puisque $\psi$ encode l'ancienne dynamique. Chez des participants humains, Momennejad et al. observent bien une meilleure adaptation quand c'est la récompense qui change.

    Ici, le rat est entraîné avec le fromage en A, puis soit le fromage passe en B (seul $r$ change), soit un couloir est bouché (seul $\mathcal P$ change).
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.2 Deux agents et deux mémoires

    On entraîne les deux agents avec le fromage en A, avec la même seed, la même politique de comportement $\varepsilon$-greedy et les mêmes $\alpha$ et $\gamma$. Puis on compare ce qu'ils ont en mémoire.
    """)


@app.cell
def _(
    AgentQ,
    AgentSR,
    alpha,
    dessiner,
    env_A,
    eps,
    gamma,
    interagir,
    mo,
    np,
    performance,
    pi0,
    plt,
    valeur_politique,
):
    N_ENTRAINEMENT = 4000  # pas d'entraînement avec le fromage en A

    agent_Q = AgentQ(env_A, gamma, alpha, eps)
    agent_SR = AgentSR(env_A, gamma, alpha, eps)  # SR de pi0
    interagir(agent_Q, env_A, N_ENTRAINEMENT, np.random.default_rng(1))
    interagir(agent_SR, env_A, N_ENTRAINEMENT, np.random.default_rng(1))

    _V_star = env_A.v_opt(gamma)
    _V_pi0 = valeur_politique(env_A, pi0, gamma)
    _Q_pi0 = env_A.r[:, None] + gamma * env_A.P @ _V_pi0

    _fig, _axs = plt.subplots(2, 2, figsize=(9, 5.8))
    dessiner(env_A, _axs[0, 0], agent_Q.Q.max(axis=1), "Q-learning, $\\max_a Q(x,a)$ appris", Q=agent_Q.Q, vmin=0, vmax=1)
    dessiner(env_A, _axs[0, 1], _V_star, "Cible de Q-learning, $V^*$ exacte", vmin=0, vmax=1)
    dessiner(env_A, _axs[1, 0], agent_SR.Q.max(axis=1), "SR, $\\max_a\\,\\psi(x,a)^\\top\\hat r$ appris", Q=agent_SR.Q, vmin=0, vmax=1)
    dessiner(env_A, _axs[1, 1], _Q_pi0.max(axis=1), "Cible de la SR, $\\max_a Q^{\\pi_0}(x,a)$ exacte", vmin=0, vmax=1)
    _fig.tight_layout()

    mo.vstack([
        mo.md(r"""
    """),
        mo.hstack([
            _fig,
            mo.vstack([
                mo.stat(f"{performance(env_A, agent_Q.Q, gamma):.2f}", label="performance Q-learning", caption="1 = optimal", bordered=True),
                mo.stat(f"{performance(env_A, agent_SR.Q, gamma):.2f}", label="performance SR (π₀)", caption="1 = optimal", bordered=True),
                mo.md(r"""
    Les deux agents ont appris à rejoindre le fromage et les flèches rouges qui montrent l'action gloutonne pointent vers A. Par contre, leurs valeurs ne sont pas les mêmes.

    - Q-learning estime $Q^*$, la valeur d'agir de façon optimale à partir de maintenant. Les valeurs restent élevées même loin du fromage puisque le rat saurait y aller directement.
    - La SR (de $\pi_0$) estime $Q^{\pi_0}$, la valeur de faire cette action puis de se promener au hasard. Loin du fromage elle est minuscule parce qu'un rat qui se promène au hasard a très peu de chances de le trouver. Mais les valeurs restent ordonnées dans le bon sens et l'action gloutonne est la bonne. C'est une étape de policy improvement.

    Plus on s'éloigne du fromage plus les valeurs de la SR sont petites, et plus elles sont sensibles au bruit d'apprentissage.
    """),
            ]),
        ], justify="start", gap=1.5, align="center"),
    ])
    return N_ENTRAINEMENT, agent_Q, agent_SR


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.3 Ce que contient chaque mémoire

    Q-learning stocke 128 valeurs Q[x, a] et lit directement la valeur d'une action.
    La SR stocke 4096 nombres pour psi[x, a, :] plus les 32 nombres de r_hat. Et elle calcule la valeur avec $Q(x,a)=\sum_{x'}\psi(x,a,x')\,\hat r(x')$. En plus de savoir quelle action vaut le plus, on peut lire où le rat passera s'il fait cette action.

    La cellule suivante montre ce que contient un $\psi(x,a,\cdot)$ et comment il donne la valeur $Q(x,a)$. Le graphique de droite est le produit terme à terme $\psi(x,a,x')\,\hat r(x')$, dont la somme vaut $Q(x,a)$.
    """)


@app.cell(hide_code=True)
def _(ACTIONS, CASE_DEPART, OPTIONS_CASES, mo):
    _NOMS_ACTIONS = ["haut", "droite", "bas", "gauche"]
    _options_actions = {f"{ACTIONS[a]}  {_NOMS_ACTIONS[a]}": a for a in range(4)}
    ui_insp_case = mo.ui.dropdown(OPTIONS_CASES, value=CASE_DEPART, label="case x")
    ui_insp_action = mo.ui.dropdown(_options_actions, value=next(iter(_options_actions)), label="action a")
    return ui_insp_action, ui_insp_case


@app.cell
def _(
    ACTIONS,
    agent_Q,
    agent_SR,
    dessiner,
    env_A,
    mo,
    plt,
    ui_insp_action,
    ui_insp_case,
):
    def _inspecter(case, action):
        env = env_A
        psi_xa = agent_SR.psi[case, action]
        r_hat = agent_SR.r_hat
        contrib = psi_xa * r_hat  # contribution de chaque case à Q(x, a)
        fig, axs = plt.subplots(1, 3, figsize=(16, 3.6))
        dessiner(env, axs[0], psi_xa, f"$\\psi(x,a,\\cdot)$ si le rat fait {ACTIONS[action]} en {env.cases[case]}", cmap="magma_r", fromage=False)
        dessiner(env, axs[1], r_hat, "Récompense apprise $\\hat r$", cmap="YlOrBr", vmin=0, vmax=1, annoter=False)
        dessiner(env, axs[2], contrib, "Contribution de chaque case $\\psi(x,a,x')\\,\\hat r(x')$")
        fig.tight_layout()
        return mo.vstack([
            fig,
            mo.hstack([
                mo.stat(f"{contrib.sum():.3f}", label="SR : Q(x, a) = Σ ψ r̂", caption="estime Q^π0", bordered=True),
                mo.stat(f"{agent_Q.Q[case, action]:.3f}", label="Q-learning : Q(x, a)", caption="estime Q* (ce n'est pas la même quantité)", bordered=True),
            ], widths="equal"),
        ])

    mo.vstack([
        mo.md(r"""
    """),
        mo.vstack([
            mo.hstack([ui_insp_case, ui_insp_action], justify="start", gap=2),
            _inspecter(ui_insp_case.value, ui_insp_action.value),
        ]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    La SR sépare donc deux choses qui ne changent pas au même rythme. La carte des futurs possibles $\psi$ ne dépend que du labyrinthe et la carte des récompenses $\hat r$ ne dépend que du fromage. La Q-table de Q-learning, elle, mélange les deux.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 4.4 Et si le fromage était en B ?

    On se place juste après le changement de fromage, avant que le rat ait fait un seul pas de plus. Si on dit à l'agent SR que la récompense est maintenant $r_B$, il lui suffit de recalculer $Q=\psi\,r_B$ sans aucune nouvelle expérience. Q-learning n'a pas de récompense à remplacer puisqu'elle est fondue dans $Q$.

    Cette situation n'est pas réaliste. En réalité personne ne prévient le rat et il doit découvrir que le fromage a bougé en allant voir, ce qui est le sujet de la partie 5. On mesure seulement ce qui serait possible si $\hat r$ était à jour.
    """)


@app.cell
def _(
    AgentQ,
    AgentSR,
    N_ENTRAINEMENT,
    alpha,
    dessiner,
    env_A,
    env_B,
    eps,
    gamma,
    interagir,
    mo,
    np,
    performance,
    plt,
):
    _n_seeds = 10
    _perf_Q, _perf_SR_ancien_r, _perf_SR_r_B = [], [], []
    for _seed in range(_n_seeds):
        _q, _sr = AgentQ(env_A, gamma, alpha, eps), AgentSR(env_A, gamma, alpha, eps)
        interagir(_q, env_A, N_ENTRAINEMENT, np.random.default_rng(_seed))
        interagir(_sr, env_A, N_ENTRAINEMENT, np.random.default_rng(_seed))
        _perf_Q.append(performance(env_B, _q.Q, gamma))
        _perf_SR_ancien_r.append(performance(env_B, _sr.Q, gamma))
        _perf_SR_r_B.append(performance(env_B, _sr.psi @ env_B.r, gamma))  # on garde psi et on remplace r_hat par r_B

    # une seule seed en image
    _q, _sr = AgentQ(env_A, gamma, alpha, eps), AgentSR(env_A, gamma, alpha, eps)
    interagir(_q, env_A, N_ENTRAINEMENT, np.random.default_rng(1))
    interagir(_sr, env_A, N_ENTRAINEMENT, np.random.default_rng(1))
    _Q_B = _sr.psi @ env_B.r
    _fig, _axs = plt.subplots(1, 3, figsize=(16, 3.6))
    dessiner(env_B, _axs[0], _q.Q.max(axis=1), f"Q-learning inchangé (perf. {performance(env_B, _q.Q, gamma):.2f})", Q=_q.Q, vmin=0, vmax=1)
    dessiner(env_B, _axs[1], _sr.Q.max(axis=1), f"SR avec l'ancien $\\hat r$ (perf. {performance(env_B, _sr.Q, gamma):.2f})", Q=_sr.Q, vmin=0, vmax=1)
    dessiner(env_B, _axs[2], _Q_B.max(axis=1), f"SR avec $\\hat r\\leftarrow r_B$ (perf. {performance(env_B, _Q_B, gamma):.2f})", Q=_Q_B, vmin=0, vmax=1)
    _fig.tight_layout()

    mo.vstack([
        mo.md(r"""
    """),
        mo.vstack([
            mo.md(f"**Performance avec le fromage en B, sans apprentissage en plus** (moyenne sur {_n_seeds} seeds)"),
            mo.hstack([
                mo.stat(f"{np.mean(_perf_Q):.2f}", label="Q-learning", bordered=True),
                mo.stat(f"{np.mean(_perf_SR_ancien_r):.2f}", label="SR avec l'ancien r̂ (A)", bordered=True),
                mo.stat(f"{np.mean(_perf_SR_r_B):.2f}", label="SR avec r̂ remplacé par r_B",
                        caption=f"min {np.min(_perf_SR_r_B):.2f}, max {np.max(_perf_SR_r_B):.2f}", bordered=True),
            ], widths="equal"),
            mo.md("Une seule seed en image :"),
            _fig,
        ]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    La performance de Q-learning est nulle puisqu'il se dirige vers l'ancien fromage. Celle de la SR avec $\hat r$ remplacé est nettement meilleure et souvent proche de l'optimum, sans une seule transition de plus. La carte $\psi$ des chemins possibles était toujours valable et seule la carte des récompenses devait changer.

    Le résultat varie beaucoup d'une seed à l'autre (voir le min et le max dans le 3ème cadre). La qualité de la SR dépend de $\psi$, donc de la façon dont l'exploration a couvert le labyrinthe avant le changement. Et comme les valeurs de $Q^{\pi_0}$ sont minuscules loin du fromage, une petite erreur sur $\psi$ suffit à brouiller l'action gloutonne dans ces cases. C'est un défaut de la SR avec la politique uniforme.

    La partie 5 teste cette différence dans des conditions plus réalistes, où l'agent n'est pas prévenu et doit s'apercevoir du changement en interagissant.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.center(mo.md(r"""
    # 5. Comment les deux méthodes s'adaptent quand l'environnement change
    """))
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.0 Protocole commun

    - On compare trois agents avec les mêmes $\gamma$, $\alpha$ et $\varepsilon$, et le même nombre de seeds.
      - Q-learning
      - SR ($\pi_0$), l'agent de la partie 3 qui apprend $\psi^{\pi_0}$ (politique uniforme) et $\hat r$
      - SR (politique gloutonne), une variante où $\psi$ évalue la politique gloutonne courante au lieu de $\pi_0$ : c'est équivalent au Q-learning avec des vecteurs, mais ce n'est plus vrai dès que $\hat r$ est appris au lieu d'être connu. Cette variante sert de témoin pour voir ce qu'il se passe quand la SR est celle de la politique qu'on suit.
    - Pendant la phase 1 l'agent fait 2500 pas d'apprentissage dans le monde initial (fromage en A, labyrinthe ouvert).
    - Pendant la phase 2 le monde a changé et l'agent fait 4000 pas de plus sans être prévenu.
    - Tous les 100 pas on calcule exactement (avec la formule de la partie 2) la performance $\dfrac{V^{\pi_{\text{glouton}}}(x_0)}{V^*(x_0)}$ de la politique gloutonne de l'agent dans le monde courant. Elle vaut $1$ si la politique est optimale et $0$ si le rat n'atteint jamais le fromage.
    - On répète l'expérience sur 20 seeds. La courbe donne la moyenne et la zone colorée l'erreur standard. Le triangle ▲ sur l'axe indique le nombre médian de pas avant que le rat mange le fromage pour la première fois après le changement.
    """)


@app.cell(hide_code=True)
def _(AgentQ, AgentSR, Labyrinthe, interagir, mo, np, performance):
    COULEURS = {"Q-learning": "#d1495b", "SR (π₀)": "#00798c", "SR (politique gloutonne)": "#edae49"}


    def une_course(fabrique, env_avant, env_apres, gamma, n1, n2, chaque, rng, depart_aleatoire):
        """un agent, une seed : n1 pas dans env_avant puis n2 dans env_apres"""
        agent = fabrique(env_avant)
        perf = []
        decouverte = np.nan  # pas où le rat mange le fromage pour la première fois après le changement

        def premier_fromage(t, x):
            nonlocal decouverte
            if env_apres.r[x] > 0 and np.isnan(decouverte):
                decouverte = t

        interagir(agent, env_avant, n1, rng, depart_aleatoire, chaque=chaque,
                  rappel=lambda t: perf.append(performance(env_avant, agent.Q, gamma)))
        interagir(agent, env_apres, n2, rng, depart_aleatoire, chaque=chaque,
                  rappel=lambda t: perf.append(performance(env_apres, agent.Q, gamma)), evenement=premier_fromage)
        return np.array(perf), decouverte


    def experience(env_avant, env_apres, fabriques, gamma=0.9, n1=2500, n2=4000, chaque=100, seeds=10, depart_aleatoire=True):
        """n1 pas avant le changement, n2 après, pour chaque agent et chaque seed
        renvoie perf[seed, mesure] et decouverte[seed] par agent"""
        agents = {nom: dict(perf=[], decouverte=[]) for nom in fabriques}
        for g in range(seeds):
            for k, (nom, fabrique) in enumerate(fabriques.items()):
                rng = np.random.default_rng([0, g, k])
                p, d = une_course(fabrique, env_avant, env_apres, gamma, n1, n2, chaque, rng, depart_aleatoire)
                agents[nom]["perf"].append(p)
                agents[nom]["decouverte"].append(d)
        agents = {nom: {cle: np.array(v) for cle, v in r.items()} for nom, r in agents.items()}
        return dict(agents=agents, n1=n1, chaque=chaque)


    def fabriques(gamma, alpha, eps):
        """les trois agents comparés"""
        return {
            "Q-learning": lambda env: AgentQ(env, gamma, alpha, eps),
            "SR (π₀)": lambda env: AgentSR(env, gamma, alpha, eps, cible="aleatoire"),
            "SR (politique gloutonne)": lambda env: AgentSR(env, gamma, alpha, eps, cible="gloutonne"),
        }


    # experience() avec des paramètres simples, en cache sur disque
    @mo.persistent_cache
    def experience_memo(fromage_avant="A", fromage_apres="A", bloques_apres=(), gamma=0.9, alpha=0.5, eps=0.2, n1=2500, n2=4000, seeds=20, depart_aleatoire=True):
        env_avant = Labyrinthe(fromage=fromage_avant)
        env_apres = Labyrinthe(fromage=fromage_apres, bloques=tuple(bloques_apres))
        return experience(env_avant, env_apres, fabriques(gamma, alpha, eps), gamma, n1=n1, n2=n2,
                          seeds=seeds, depart_aleatoire=depart_aleatoire)

    return COULEURS, experience_memo, fabriques


@app.cell(hide_code=True)
def _(COULEURS, mo, np, plt):
    def tracer_courbes(res, ax, titre="", afficher_decouverte=True):
        """performance moyenne +- erreur standard, t = 0 au changement"""
        n1, chaque = res["n1"], res["chaque"]
        K1 = n1 // chaque + 1  # nombre de mesures avant le changement
        for nom, r in res["agents"].items():
            P = r["perf"]
            t = np.concatenate([np.arange(0, n1 + 1, chaque) - n1, np.arange(0, P.shape[1] - K1) * chaque])
            m, se = P.mean(axis=0), P.std(axis=0, ddof=1) / np.sqrt(len(P))
            c = COULEURS.get(nom)
            for morceau, label in ((slice(None, K1), None), (slice(K1, None), nom)):  # avant puis après le changement
                ax.plot(t[morceau], m[morceau], color=c, lw=2, label=label)
                ax.fill_between(t[morceau], (m - se)[morceau], (m + se)[morceau], color=c, alpha=.2)
            if afficher_decouverte and np.isfinite(r["decouverte"]).any():
                ax.plot(np.nanmedian(r["decouverte"]), -0.035, marker="^", color=c, ms=9, clip_on=False, zorder=5)
        ax.axvline(0, color="k", ls="--", lw=1)
        ax.text(0, 1.08, "  changement", fontsize=9, va="top")
        ax.set_ylim(-0.02, 1.08); ax.set_xlabel("pas d'interaction (0 = changement)"); ax.set_ylabel("performance (0 à 1)")
        ax.set_title(titre); ax.legend(loc="lower left", fontsize=9, framealpha=.9); ax.grid(alpha=.25)


    def resume(res):
        """résumé par agent : 1er fromage, temps à 90 %, part de seeds OK, perf. finale"""
        n1, chaque = res["n1"], res["chaque"]
        K1 = n1 // chaque + 1
        sortie = {}
        for nom, r in res["agents"].items():
            P = r["perf"][:, K1:]
            t90 = np.array([chaque * np.argmax(p >= 0.9) if (p >= 0.9).any() else np.nan for p in P])
            moy = P.mean(0)
            sortie[nom] = dict(
                decouverte=np.nanmedian(r["decouverte"]) if np.isfinite(r["decouverte"]).any() else np.nan,
                t90=chaque * np.argmax(moy >= 0.9) if (moy >= 0.9).any() else np.nan,
                ok=np.isfinite(t90).mean(),
                finale=P[:, -5:].mean(),
            )
        return sortie


    def _pas(v):
        return "jamais" if np.isnan(v) else f"{v:.0f} pas"


    def tableau_de_bord(res, titre, avec_decouverte=True, controles=None, note=None):
        """cartes par agent, puis onglets Courbes et Tableau"""
        stats = resume(res)
        _cartes = [
            mo.stat(_pas(s["t90"]), label=nom, bordered=True,
                    caption=(f"pour que la courbe moyenne revienne à 90 %, {s['ok']:.0%} des seeds y arrivent, perf. finale {s['finale']:.2f}"
                             + (f", 1er fromage après {_pas(s['decouverte'])} (médiane)" if avec_decouverte else "")))
            for nom, s in stats.items()
        ]
        cartes = mo.vstack([mo.hstack(_cartes[:2], widths="equal"), mo.hstack([_cartes[2], mo.md("")], widths="equal")])

        fig, ax = plt.subplots(figsize=(10, 4.2))
        tracer_courbes(res, ax, titre, afficher_decouverte=avec_decouverte)
        fig.tight_layout()

        entete = "| agent | " + ("1er fromage (médiane) | " if avec_decouverte else "") + "courbe moyenne à 90 % | seeds OK | perf. finale |"
        sep = "|---|" + ("---|" if avec_decouverte else "") + "---|---|---|"
        lignes = [f"| {nom} | " + (f"{_pas(s['decouverte'])} | " if avec_decouverte else "")
                  + f"{_pas(s['t90'])} | {s['ok']:.0%} | {s['finale']:.2f} |" for nom, s in stats.items()]
        tableau = mo.md("\n".join([entete, sep] + lignes))

        onglets = mo.ui.tabs({"Courbes": fig, "Tableau": tableau})
        return mo.vstack([x for x in (controles, cartes, note, onglets) if x is not None])

    return (tableau_de_bord,)


@app.cell(hide_code=True)
def _(alpha, eps, fabriques, gamma):
    FABRIQUES = fabriques(gamma, alpha, eps)
    return (FABRIQUES,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.1 Changement de récompense, le fromage passe de A à B

    Le labyrinthe ne change pas, donc $\mathcal P$ non plus. Seule $r$ change. Le rat doit s'en rendre compte en allant voir puisqu'il ne voit le fromage qu'au moment où il le mange.
    """)


@app.cell
def _(alpha, eps, experience_memo, gamma, tableau_de_bord):
    res1 = experience_memo("A", "B", (), gamma, alpha, eps, seeds=20)
    mo.vstack([
        mo.md(r"""
    """),
        tableau_de_bord(res1, "Changement de récompense (le fromage passe de A à B)"),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Pour comprendre ce qui se passe on regarde ce que chaque agent croit à deux moments, au moment du changement puis juste après le premier fromage mangé en B. C'est là que les deux mémoires se comportent le plus différemment.
    """)


@app.cell
def _(FABRIQUES, dessiner, env_A, env_B, gamma, interagir, np, plt):
    def _avant_apres_decouverte(fabrique, seed):
        """Q au moment du changement et juste après le 1er fromage mangé en B"""
        rng = np.random.default_rng([7, seed])
        agent = fabrique(env_A)
        interagir(agent, env_A, 2500, rng)
        Q_avant = agent.Q.copy()
        t_dec = []

        def evenement(t, x):
            if env_B.r[x] > 0:
                t_dec.append(t)
                return True

        interagir(agent, env_B, 8000, rng, evenement=evenement)
        return Q_avant, agent.Q.copy(), (t_dec[0] if t_dec else None)

    _seed = 1
    _fig, _axs = plt.subplots(2, 3, figsize=(15, 7.2))
    for _ligne, _nom in enumerate(["Q-learning", "SR (π₀)"]):
        _Q_av, _Q_ap, _t_dec = _avant_apres_decouverte(FABRIQUES[_nom], _seed)
        dessiner(env_B, _axs[_ligne, 0], _Q_av.max(axis=1), f"{_nom} au moment du changement", Q=_Q_av, vmin=0, vmax=1)
        dessiner(env_B, _axs[_ligne, 1], _Q_ap.max(axis=1), f"{_nom} après le 1er fromage en B (pas {_t_dec})", Q=_Q_ap, vmin=0, vmax=1)
        dessiner(env_B, _axs[_ligne, 2], env_B.v_opt(gamma), "$V^*$ avec le fromage en B (référence)", vmin=0, vmax=1)
    _fig.tight_layout()
    mo.vstack([
        mo.md(r"""
    """),
        _fig,
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    - Pour Q-learning le premier fromage mangé en B ne met à jour que la case juste à côté de B. La valeur $0{,}45$ correspond à un pas $\alpha=0.5$ vers $\gamma\times1$. Le rat devra repasser de nombreuses fois avant que l'information "B vaut 1" remonte case par case, comme dans la partie 1. Les petites valeurs qu'on voit ailleurs (environ $0{,}15$) sont des restes de l'ancienne carte vers A, puisqu'il n'y a pas d'autre source de récompense connue.Elles s'effacent lentement elles aussi.
    - Pour la SR ($\pi_0$) le rat apprend $\hat r(B)=1$ et une seule case de $\hat r$ change. Mais $Q=\psi\,\hat r$ utilise un $\psi$ qui connaît déjà le chemin de chaque case vers B, donc toute la carte de valeurs est mise à jour d'un coup. Les flèches pointent maintenant vers B sans que le rat ait eu besoin d'y retourner.

    Quand le fromage bouge il suffit donc de corriger $\hat r$, ce qui répond à la question posée à la fin de la partie 1.
    """)


@app.cell(hide_code=True)
def _(mo):
    form_recompense = mo.md(r"""
    {avant} {apres}

    {gamma_} {eps_} {alpha_}

    {n_seeds} {n1} {n2}

    {depart_alea}
    """).batch(
        avant=mo.ui.dropdown(["A", "B"], value="A", label="fromage avant"),
        apres=mo.ui.dropdown(["A", "B"], value="B", label="fromage après"),
        gamma_=mo.ui.slider(0.7, 0.98, step=0.01, value=0.9, label="γ", show_value=True),
        eps_=mo.ui.slider(0.0, 0.5, step=0.05, value=0.2, label="ε (exploration)", show_value=True),
        alpha_=mo.ui.slider(0.1, 1.0, step=0.1, value=0.5, label="α (pas)", show_value=True),
        n_seeds=mo.ui.slider(2, 20, step=1, value=8, label="seeds", show_value=True),
        n1=mo.ui.slider(500, 4000, step=500, value=2500, label="pas avant", show_value=True),
        n2=mo.ui.slider(1000, 6000, step=500, value=4000, label="pas après", show_value=True),
        depart_alea=mo.ui.switch(value=True, label="départs aléatoires"),
    ).form(submit_button_label="Lancer l'expérience")
    return (form_recompense,)


@app.cell
def _(experience_memo, form_recompense, mo, tableau_de_bord):
    def _note_recompense(p):
        if p["avant"] == p["apres"]:
            return mo.md("Le fromage ne bouge pas : c'est un **témoin**, les courbes doivent rester plates.").callout(kind="info")
        return mo.md("Le labyrinthe ne change pas, seule $r$ change. Comparez le temps pour revenir à 90 % "
                     "avec le premier fromage mangé (▲).").callout(kind="info")

    if form_recompense.value is None:
        _vue = mo.vstack([
            form_recompense,
            mo.md("Choisissez les réglages puis cliquez sur **Lancer l'expérience**.").callout(kind="neutral"),
        ])
    else:
        _p = form_recompense.value
        _res = experience_memo(_p["avant"], _p["apres"], (), round(_p["gamma_"], 2), round(_p["alpha_"], 2),
                               round(_p["eps_"], 2), n1=int(_p["n1"]), n2=int(_p["n2"]),
                               seeds=int(_p["n_seeds"]), depart_aleatoire=bool(_p["depart_alea"]))
        _vue = tableau_de_bord(_res, f"Réapprentissage (fromage {_p['avant']} → {_p['apres']})",
                               controles=form_recompense, note=_note_recompense(_p))
    mo.vstack([
        mo.md(r"""
    Les réglages permettent de changer les paramètres de l'expérience et même le sens du changement. Avec "A → A" rien ne change et les courbes doivent rester plates.
    """),
        _vue,
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Ces résultats sont obtenus sur 20 seeds avec les réglages par défaut. Les chiffres donnent seulement des ordres de grandeur et ils varient avec les paramètres.

    - Pour Q-learning la performance tombe à $0$ au moment du changement parce que la table dit toujours d'aller en A. Elle remonte ensuite lentement, au rythme où l'information se propage depuis B. Il lui faut plus d'un millier de pas pour retrouver 90 % de la performance optimale.
    - Pour la SR ($\pi_0$) la performance est aussi nulle au moment du changement puisque le rat ne sait pas encore que le fromage a bougé. Mais elle remonte plusieurs fois plus vite. Dès que le rat mange le fromage en B, $\hat r$ est corrigé et $\psi$ fait le reste. Le triangle ▲ montre que le temps d'attente vient surtout de la découverte du nouveau fromage et pas de la propagation de la valeur.
    - La SR (politique gloutonne) découvre B très vite (son triangle ▲ est le plus à gauche) mais elle progresse ensuite de façon peu fiable. Dans cette expérience une bonne partie des seeds n'atteint jamais 90 %.

    Dans tous les cas le rat doit manger une première fois le fromage en B. Sans ça, aucun agent ne peut deviner que $r$ a changé. L'avantage de la SR porte sur ce qui se passe après.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.2 Changement de transition, on bouche un couloir

    Cette fois le fromage reste en A mais on bouche le passage central, qui est le chemin le plus court vers A, et le rat devra faire un détour. La récompense n'a pas changé, c'est la dynamique $\mathcal P$ qui change.

    D'après la formule $M^\pi=(\mathbf I-\gamma\mathcal P^\pi)^{-1}$ de la partie 2, la matrice $M^\pi$ dépend de $\mathcal P^\pi$. Si $\mathcal P$ change alors $M$ change aussi. On peut le voir de façon exacte sans aucun apprentissage.
    """)


@app.cell
def _(
    PORTES,
    dessiner,
    env_A,
    gamma,
    mo,
    np,
    plt,
    politique_aleatoire,
    sr_exacte,
    x0,
):
    env_C = env_A.modifie(bloques=PORTES["passage central (le chemin le plus court)"])

    _M_avant = sr_exacte(env_A, politique_aleatoire(env_A), gamma)
    _M_apres = sr_exacte(env_C, politique_aleatoire(env_C), gamma)

    _fig, _axs = plt.subplots(1, 4, figsize=(20, 3.6))
    dessiner(env_A, _axs[0], env_A.r, "Avant", cmap="YlOrBr", vmin=0, vmax=1, annoter=False)
    dessiner(env_A, _axs[1], _M_avant[x0], "$M^{\\pi_0}(x_0,\\cdot)$ avant", cmap="magma_r", vmin=0, vmax=_M_avant[x0].max(), fromage=False)
    dessiner(env_C, _axs[2], _M_apres[x0], "$M^{\\pi_0}(x_0,\\cdot)$ avec le passage central bouché", cmap="magma_r",
             vmin=0, vmax=_M_avant[x0].max(), fromage=False)
    dessiner(env_C, _axs[3], _M_apres[x0] - _M_avant[x0], "Différence (après moins avant)", cmap="RdBu", vmin=-1, vmax=1, fromage=False)

    mo.vstack([
        mo.md(r"""
    """),
        mo.vstack([
            _fig,
            mo.hstack([
                mo.stat(f"{np.linalg.norm(_M_apres - _M_avant) / np.linalg.norm(_M_avant):.2f}",
                        label="changement relatif de toute la matrice SR", bordered=True),
                mo.stat(f"{np.linalg.norm(_M_apres[x0] - _M_avant[x0]) / np.linalg.norm(_M_avant[x0]):.2f}",
                        label="changement relatif de la ligne du départ x0", bordered=True),
            ], widths="equal"),
        ]),
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    Un seul passage est bouché mais toute la matrice $M$ change. Le rat qui se promène au hasard ne peut plus traverser le centre, donc la répartition de ses visites futures change pour beaucoup de cases. La SR a mémorisé l'ancienne dynamique et elle doit être réapprise.

    On le mesure avec le même protocole.
    """)


@app.cell
def _(PORTES, alpha, eps, experience_memo, gamma, tableau_de_bord):
    res2 = experience_memo("A", "A", tuple(PORTES["passage central (le chemin le plus court)"]), gamma, alpha, eps, seeds=20)
    mo.vstack([
        mo.md(r"""
    """),
        tableau_de_bord(res2, "Changement de dynamique (passage central bouché)", avec_decouverte=False),
    ])


@app.cell(hide_code=True)
def _(PORTES, mo):
    _options_portes = {"aucun couloir bouché (témoin)": "aucun", **{k: k for k in PORTES}}
    form_dynamique = mo.md(r"""
    {porte}

    {gamma_} {eps_} {alpha_}

    {n_seeds} {n1} {n2}

    {depart_alea}
    """).batch(
        porte=mo.ui.dropdown(_options_portes, value=list(PORTES)[0], label="couloir bouché"),
        gamma_=mo.ui.slider(0.7, 0.98, step=0.01, value=0.9, label="γ", show_value=True),
        eps_=mo.ui.slider(0.0, 0.5, step=0.05, value=0.2, label="ε (exploration)", show_value=True),
        alpha_=mo.ui.slider(0.1, 1.0, step=0.1, value=0.5, label="α (pas)", show_value=True),
        n_seeds=mo.ui.slider(2, 20, step=1, value=8, label="seeds", show_value=True),
        n1=mo.ui.slider(500, 4000, step=500, value=2500, label="pas avant", show_value=True),
        n2=mo.ui.slider(1000, 6000, step=500, value=4000, label="pas après", show_value=True),
        depart_alea=mo.ui.switch(value=True, label="départs aléatoires"),
    ).form(submit_button_label="Lancer l'expérience")
    return (form_dynamique,)


@app.cell
def _(PORTES, experience_memo, form_dynamique, mo, tableau_de_bord):
    def _note_dynamique(p):
        if p["porte"] not in PORTES:
            return mo.md("Aucun couloir n'est bouché : c'est un **témoin**, les courbes doivent rester plates.").callout(kind="info")
        if not p["depart_alea"]:
            return mo.md("Avec un départ fixe le rat reste longtemps coincé près de son point de départ. "
                         "On mesure alors surtout un problème d'exploration et pas d'adaptation.").callout(kind="warn")
        return mo.md("Seule la dynamique $\\mathcal P$ change. $\\psi$ décrit l'ancien labyrinthe et doit être réappris.").callout(kind="info")

    if form_dynamique.value is None:
        _vue = mo.vstack([
            form_dynamique,
            mo.md("Choisissez le couloir et les réglages puis cliquez sur **Lancer l'expérience**.").callout(kind="neutral"),
        ])
    else:
        _p = form_dynamique.value
        _res = experience_memo("A", "A", tuple(PORTES.get(_p["porte"], [])), round(_p["gamma_"], 2), round(_p["alpha_"], 2),
                               round(_p["eps_"], 2), n1=int(_p["n1"]), n2=int(_p["n2"]),
                               seeds=int(_p["n_seeds"]), depart_aleatoire=bool(_p["depart_alea"]))
        _titre = _p["porte"].capitalize() if _p["porte"] in PORTES else "Aucun couloir bouché"
        _vue = tableau_de_bord(_res, f"Réapprentissage · {_titre}", avec_decouverte=False,
                               controles=form_dynamique, note=_note_dynamique(_p))
    mo.vstack([
        mo.md(r"""
    Les réglages permettent de choisir le couloir à boucher (ou aucun, pour avoir un témoin) et les paramètres.
    """),
        _vue,
    ])


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    - Le gain observé en 5.1 a disparu. Les trois courbes sont du même ordre de grandeur et il faut plus de 3000 pas pour atteindre 90 %, quand l'agent y arrive.
    - La SR ($\pi_0$) n'a pas d'avantage. L'écart avec Q-learning reste quand même du même ordre que l'incertitude. On ne peut donc pas dire que la SR est moins bonne, seulement qu'elle n'est pas meilleure. Cela s'explique parce que $\psi$ doit être réappris avec la même propagation pas à pas que Q-learning et parce que les valeurs de $Q^{\pi_0}$ sont minuscules loin du fromage. Une petite erreur sur $\psi$ suffit alors à brouiller l'action gloutonne.
    - C'est ce que prédisaient Momennejad et al. (2017) et Russek et al. (2017).

    Ici les départs sont aléatoires, ce qui oblige le rat à visiter toutes les cases, y compris autour du passage bouché. Avec un départ fixe le rat reste longtemps coincé près de son point de départ et presque tous les agents échouent. On mesure alors surtout un problème d'exploration et pas d'adaptation. La case "départs aléatoires" des réglages permet de le vérifier.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.3 Pourquoi la SR de la politique gloutonne s'adapte moins bien que celle de $\pi_0$

    La SR dépend de la politique, car $M^\pi$ dépend de $\pi$.

    - $\psi^{\pi_0}$ (politique uniforme) décrit où mène chaque chemin quand on se promène au hasard. Cette information ne dépend pas du fromage et reste valable quand il bouge.
    - $\psi^{\pi_{\text{glouton}}}$ décrit où ira le rat en suivant sa politique actuelle, c'est-à-dire vers A. Quand le fromage passe en B cette carte est périmée. Elle prédit que presque partout on finit en A et ne dit presque rien sur B. Même avec $\hat r(B)=1$ la valeur $Q=\psi\hat r$ reste très faible presque partout. Il faut réapprendre $\psi$ pour la nouvelle politique et on retombe sur un apprentissage lent comme celui de Q-learning.

    On parle dans ce cas de *policy revaluation*. C'est une limite de principe de la SR, qui permet de réutiliser ce qu'on sait de la dynamique pour une politique donnée mais pas pour toutes.
    """)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### 5.4 Bilan

    | | Q-learning | SR ($\pi_0$) | SR (politique gloutonne) |
    |---|---|---|---|
    | ce qui est appris | $Q^*$ (récompense et dynamique mélangées) | $\psi^{\pi_0}$ (dynamique seule) et $\hat r$ | $\psi^{\pi_{\text{glouton}}}$ et $\hat r$ |
    | quand la récompense change | lent, propagation case par case | rapide, il suffit de découvrir le nouveau $\hat r$ | peu fiable, car la carte est périmée (5.3) |
    | quand la dynamique change | lent | lent | lent |
    | mémoire | $n\times\lvert\mathcal A\rvert=128$ | $n^2\times\lvert\mathcal A\rvert+n=4128$ | pareil |
    | point faible | rien n'est réutilisable | fragile car les valeurs sont minuscules loin du but | dépend de la politique courante |


    - Séparer où mènent les chemins ($\psi$) et ce que rapporte chaque case ($\hat r$) permet de s'adapter vite à un changement de récompense avec peu de nouvelle expérience.
    - La SR n'apporte rien d'automatique quand la dynamique change, puisque $M^\pi$ dépend de $\mathcal P^\pi$ et doit être réappris.
    - La SR tabulaire coûte $n^2$ en mémoire, ce qui explose quand l'espace d'états grandit. En grande dimension on le remplace par des représentations apprises, ou "successor features", qui sont en quelque sorte la version continue.
    """)



@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Conclusion
 
    Q-learning et la SR apprennent tous les deux à rejoindre le fromage, mais ils ne gardent pas la même chose en mémoire. Q-learning garde une table $Q(x,a)$ où la dynamique et la récompense sont mélangées, et la SR garde une carte $\psi(x,a)$ de ce que le rat visitera ensuite ainsi qu'une table de récompenses $\hat r$, avec $Q=\psi^\top\hat r$.
 
 
    - Sur la tâche de départ la SR n'apprend pas plus vite. Quand la récompense est connue et qu'elle évalue la politique gloutonne, elle correspond exactement au Q-learning, mais avec des vecteurs.
    - Quand le fromage bouge, la SR de la politique uniforme retrouve une bonne politique plusieurs fois plus vite que Q-learning. Puisque $\psi$ reste valable, il suffit de corriger $\hat r$ et le temps qui reste est surtout celui qu'il faut pour découvrir le nouveau fromage.
    - Quand un couloir est bouché, ce gain disparaît. $M^\pi=(\mathbf I-\gamma\mathcal P^\pi)^{-1}$ dépend de $\mathcal P$ donc $\psi$ doit être réappris.
    - La SR de la politique gloutonne s'adapte mal à un changement de récompense parce que sa carte décrit où mène la politique actuelle et non le labyrinthe en général.
 
    Nos expériences présentées ont des limites, en particulier : on a un seul labyrinthe de 32 cases, déterministe, un seul jeu d'hyperparamètres par défaut et 20 seeds.
    
    
    Pour aller plus loin, on peut :
 
    - Remplacer les vecteurs one-hot par des "successor features" (Barreto et al., 2017),
    - Apprendre la SR de plusieurs politiques et choisir avec une "generalized policy improvement", ce qui permet de contourner en partie la limite de la policy revaluation (Barreto et al., 2017),
    - Explorer comment la SR pourrait aider à choisir des sous-buts pour apprendre des options, en indiquant quels états sont souvent visités à long terme (Machado et al., 2023).
    """)
 


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ### Références

    - Farahmand, A. (2025). _Foundations of reinforcement learning_. https://amfarahmand.github.io/IntroRL/lectures/FRL.pdf
    - DeepMind. (2020). _Fast reinforcement learning through the composition of behaviours_ [Blog post]. https://deepmind.google/blog/fast-reinforcement-learning-through-the-composition-of-behaviours/
    - Dayan, P. (1993). Improving generalization for temporal difference learning: The successor representation. _Neural Computation, 5_(4), 613–624.
    - Watkins, C. & Dayan, P. (1992). *Q-learning.* Machine Learning, 8, 279–292.
    - Russek, E. M., Momennejad, I., Botvinick, M. M., Gershman, S. J. & Daw, N. D. (2017). *Predictive representations can link model-based reinforcement learning to model-free mechanisms.* PLoS Computational Biology, 13(9), e1005768.
    - Momennejad, I., Russek, E. M., Cheong, J. H., Botvinick, M. M., Daw, N. D. & Gershman, S. J. (2017). *The successor representation in human reinforcement learning.* Nature Human Behaviour, 1, 680–692.
    - Barreto, A., Dabney, W., Munos, R., Hunt, J. J., Schaul, T., van Hasselt, H., & Silver, D. (2017). Successor features for transfer in reinforcement learning. *Advances in Neural Information Processing Systems, 30*.
    - Machado, M. C., Barreto, A., Precup, D. & Bowling, M. (2023). Temporal Abstraction in Reinforcement Learning with the Successor Representation. Journal of Machine Learning Research, 24

    ### Contributions
    - Robin GETTO : recherches, introduction, 0, 2
    - Pierre VU : recherches, 1, 3
    - David CHHOA : recherches, 4, 5, Conclusion

    """)


if __name__ == "__main__":
    app.run()
