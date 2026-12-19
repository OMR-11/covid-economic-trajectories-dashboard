"""Application Panel : chaque session possède ses propres widgets et callbacks."""
from pathlib import Path
import io
import pandas as pd
import numpy as np
import panel as pn
import plotly.express as px

pn.extension("plotly", "tabulator", sizing_mode="stretch_width")

def creer_application(table, diagnostic=False):
    df_projet = table.copy()
    df_projet["groupe"] = pd.to_numeric(df_projet["groupe"], errors="raise").astype("Int64")
    assert not df_projet.duplicated(["country_id", "year"]).any()
    indicateurs_carte = {
        "Croissance du PIB (%)": "gdp_growth_annual",
        "Chômage (%)": "unemployment_rate",
        "Inflation (%)": "inflation_cpi",
        "PIB par habitant (USD courants)": "gdp_per_capita_current_usd",
        "Cas déclarés par million": "cas_pm",
        "Décès déclarés par million": "deces_pm",
        "Indice de restrictions (0–100)": "restrictions"
    }

    filtre_continent = pn.widgets.Select(
        name="Continent",
        options=["Tous"] + sorted(
            df_projet["continent"].dropna().unique().tolist()
        ),
        value="Tous",
        width=200
    )

    annee_carte = pn.widgets.Select(
        name="Année de la carte",
        options=[2018, 2019, 2020, 2021, 2022],
        value=2020,
        width=160
    )

    indicateur_carte = pn.widgets.Select(
        name="Indicateur de la carte",
        options=indicateurs_carte,
        value="gdp_growth_annual",
        width=260
    )

    indicateurs_economiques = {
        "Croissance du PIB (%)": "gdp_growth_annual",
        "Chômage (%)": "unemployment_rate",
        "Inflation (%)": "inflation_cpi",
        "PIB par habitant (USD courants)": "gdp_per_capita_current_usd"
    }

    noms_economie = {
        colonne: nom
        for nom, colonne in indicateurs_economiques.items()
    }

    liste_pays = sorted(df_projet["country_name"].dropna().unique())

    choix_pays_evolution = pn.widgets.MultiChoice(
        name="Pays et territoires à comparer",
        options=liste_pays,
        value=[
            pays for pays in ["Canada", "France", "United States"]
            if pays in liste_pays
        ],
        sizing_mode="stretch_width"
    )

    indicateur_evolution = pn.widgets.Select(
        name="Indicateur",
        options=indicateurs_economiques,
        value="gdp_growth_annual",
        width=260
    )

    def creer_evolution(donnees, pays, variable):
        donnees = donnees.copy()

        donnees = (
            donnees.loc[donnees["country_name"].isin(pays)]
            .sort_values(["country_name", "year"])
        )

        if donnees.empty or donnees[variable].notna().sum() == 0:
            return pn.pane.Markdown(
                "**Aucune donnée disponible. Choisis un autre pays "
                "ou un autre indicateur.**"
            )

        figure = px.line(
            donnees,
            x="year",
            y=variable,
            color="country_name",
            markers=True,
            labels={
                "year": "Année",
                variable: noms_economie[variable],
                "country_name": "Pays / territoire"
            },
            title=noms_economie[variable]
        )

        # Une valeur manquante interrompt la courbe.
        figure.update_traces(connectgaps=False)

        figure.update_xaxes(
            dtick=1,
            range=[2017.8, 2022.2]
        )

        figure.update_layout(
            height=420,
            legend=dict(orientation="h", y=-0.2)
        )

        return pn.pane.Plotly(
            figure,
            sizing_mode="stretch_width"
        )

    indicateurs_ecarts = {
        "Croissance du PIB (%)": "gdp_growth_annual",
        "Chômage (%)": "unemployment_rate",
        "Inflation (%)": "inflation_cpi"
    }

    indicateur_ecarts = pn.widgets.Select(
        name="Indicateur",
        options=indicateurs_ecarts,
        value="gdp_growth_annual",
        width=260
    )

    annee_ecarts = pn.widgets.Select(
        name="Année comparée",
        options=[2020, 2021, 2022],
        value=2020,
        width=150
    )

    nombre_ecarts = pn.widgets.IntSlider(
        name="Nombre de pays affichés",
        start=5,
        end=25,
        step=5,
        value=10,
        width=250
    )

    def creer_ecarts(donnees, variable, annee, nombre):
        donnees = donnees.copy()

        tableau = (
            donnees.pivot(
                index="country_name",
                columns="year",
                values=variable
            )
            .reindex(columns=[2018, 2019, annee])
        )

        # Les deux années doivent être disponibles pour la référence.
        reference_complete = (
            tableau[[2018, 2019]].notna().all(axis=1)
        )

        tableau["reference"] = (
            tableau[[2018, 2019]].mean(axis=1)
            .where(reference_complete)
        )

        tableau["valeur"] = tableau[annee]
        tableau["ecart"] = tableau["valeur"] - tableau["reference"]

        tableau = tableau.dropna(subset=["ecart"])

        if tableau.empty:
            return pn.pane.Markdown(
                "**Aucune comparaison disponible pour cette sélection.**"
            )

        # Sélectionner les écarts les plus importants, quel que soit leur signe.
        pays_retenus = tableau["ecart"].abs().nlargest(nombre).index

        tableau = (
            tableau.loc[pays_retenus]
            .sort_values("ecart")
            .reset_index()
        )

        figure = px.bar(
            tableau,
            x="ecart",
            y="country_name",
            orientation="h",
            hover_data={
                "reference": ":.2f",
                "valeur": ":.2f",
                "ecart": ":.2f"
            },
            labels={
                "ecart": "Écart en points de pourcentage",
                "country_name": "Pays / territoire",
                "reference": "Moyenne 2018–2019",
                "valeur": str(annee)
            },
            title=(
                f"{noms_economie[variable]} : "
                f"{annee} comparé à 2018–2019"
            )
        )

        figure.add_vline(x=0, line_color="gray")

        figure.update_layout(
            height=max(420, 25 * len(tableau)),
            showlegend=False
        )

        return pn.pane.Plotly(
            figure,
            sizing_mode="stretch_width"
        )

    assert "groupe" in df_projet.columns, (
        "Exécute la cellule du clustering ou recharge "
        "donnees_projet_avec_groupes.csv."
    )

    noms_indicateurs = {
        colonne: nom
        for nom, colonne in indicateurs_carte.items()
    }

    def donnees_annuelles(donnees, annee, colonnes):
        donnees = donnees.copy()

        return (
            donnees.loc[donnees["year"].eq(annee)]
            .dropna(subset=colonnes)
            .copy()
        )

    def afficher_graphique(figure, commentaire):
        figure.update_layout(template="plotly_white")

        return pn.Column(
            pn.pane.Plotly(
                figure,
                sizing_mode="stretch_width"
            ),
            commentaire,
            sizing_mode="stretch_width"
        )

    annee_relation = pn.widgets.Select(
        name="Année",
        options=[2020, 2021, 2022],
        value=2020,
        width=120
    )

    x_relation = pn.widgets.Select(
        name="Indicateur sanitaire",
        options={
            nom: colonne
            for nom, colonne in indicateurs_carte.items()
            if colonne in ["cas_pm", "deces_pm", "restrictions"]
        },
        value="deces_pm",
        width=260
    )

    y_relation = pn.widgets.Select(
        name="Indicateur économique",
        options=indicateurs_economiques,
        value="gdp_growth_annual",
        width=260
    )

    def creer_relation(donnees, annee, x, y):
        donnees = donnees_annuelles(donnees, annee, [x, y])

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucune donnée disponible pour cette sélection.**"
            )

        # Une corrélation nécessite suffisamment de valeurs distinctes.
        if (
            len(donnees) >= 3
            and donnees[x].nunique() > 1
            and donnees[y].nunique() > 1
        ):
            rho = donnees[x].corr(donnees[y], method="spearman")
            texte_rho = f"{rho:.3f}"
        else:
            texte_rho = "non calculable"

        figure = px.scatter(
            donnees,
            x=x,
            y=y,
            hover_name="country_name",
            labels=noms_indicateurs,
            title=f"Situation sanitaire et économie — {annee}",
            opacity=0.7,
            height=450
        )

        commentaire = (
            f"**{len(donnees)} pays/territoires. "
            f"Corrélation de Spearman : {texte_rho}.** "
            "Une association ne prouve pas une causalité."
        )

        return afficher_graphique(figure, commentaire)

    annee_classement = pn.widgets.Select(
        name="Année",
        options=list(range(2018, 2023)),
        value=2022,
        width=120
    )

    variable_classement = pn.widgets.Select(
        name="Indicateur",
        options=indicateurs_carte,
        value="inflation_cpi",
        width=260
    )

    ordre_classement = pn.widgets.Select(
        name="Valeurs affichées",
        options=["Les plus fortes", "Les plus faibles"],
        width=200
    )

    nombre_classement = pn.widgets.IntSlider(
        name="Nombre de pays",
        start=5,
        end=25,
        step=5,
        value=10,
        width=220
    )

    def creer_classement(donnees, annee, variable, ordre, nombre):
        donnees = donnees_annuelles(donnees, annee, [variable])

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucune donnée disponible. "
                "Les indicateurs COVID concernent 2020–2022.**"
            )

        if ordre == "Les plus fortes":
            donnees = donnees.nlargest(nombre, variable)
        else:
            donnees = donnees.nsmallest(nombre, variable)

        donnees = donnees.sort_values(variable)

        figure = px.bar(
            donnees,
            x=variable,
            y="country_name",
            orientation="h",
            labels={
                **noms_indicateurs,
                "country_name": "Pays / territoire"
            },
            title=f"{noms_indicateurs[variable]} — {annee}",
            height=max(420, 26 * len(donnees))
        )

        return afficher_graphique(
            figure,
            "**Classement parmi les valeurs renseignées.** "
            "Une valeur élevée ne signifie pas nécessairement "
            "une meilleure situation."
        )

    changements_carte_profils = {}

    for variable, nom in {
        "gdp_growth_annual": "Croissance",
        "unemployment_rate": "Chômage",
        "inflation_cpi": "Inflation"
    }.items():

        table = (
            df_projet.pivot(
                index="country_id",
                columns="year",
                values=variable
            )
            .reindex(columns=[2018, 2019, 2020, 2022])
        )

        reference = (
            table[[2018, 2019]].mean(axis=1)
            .where(table[[2018, 2019]].notna().all(axis=1))
        )

        for annee in [2020, 2022]:
            changements_carte_profils[f"{nom} {annee}"] = (
                table[annee] - reference
            )

    profils_dashboard = pd.DataFrame(changements_carte_profils)

    groupes_pays = df_projet[
        ["country_id", "groupe"]
    ].drop_duplicates()

    assert not groupes_pays["country_id"].duplicated().any()

    profils_dashboard = profils_dashboard.join(
        groupes_pays.set_index("country_id"),
        validate="one_to_one"
    )

    attributs_groupes = pn.widgets.MultiChoice(
        name="Écarts à afficher",
        options=list(changements_carte_profils),
        value=list(changements_carte_profils),
        sizing_mode="stretch_width"
    )

    def creer_profils(donnees, attributs):
        if not attributs:
            return pn.pane.Markdown(
                "**Choisis au moins un attribut.**"
            )

        codes = donnees.copy()["country_id"].unique()

        donnees = (
            profils_dashboard.loc[
                profils_dashboard.index.isin(codes)
            ]
            .dropna(subset=["groupe"])
        )

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucun pays classé dans cette sélection.**"
            )

        effectifs = donnees.groupby("groupe").size()

        medianes = (
            donnees.groupby("groupe")[attributs]
            .median()
            .T
        )

        medianes.columns = [
            f"Groupe {int(g)} (n={effectifs.loc[g]})"
            for g in medianes.columns
        ]

        figure = px.imshow(
            medianes,
            text_auto=".2f",
            aspect="auto",
            color_continuous_scale="RdBu_r",
            color_continuous_midpoint=0,
            labels={"color": "Écart (points)"},
            title="Écarts médians à la moyenne 2018–2019",
            height=450
        )

        return afficher_graphique(
            figure,
            "**Groupes exploratoires à faible séparation.** "
            "Les groupes restent fixes ; les médianes décrivent "
            "les pays sélectionnés. Les pays non classés sont "
            "exclus de ce panneau."
        )

    annee_distribution = pn.widgets.Select(
        name="Année",
        options=list(range(2018, 2023)),
        value=2020,
        width=120
    )

    variable_distribution = pn.widgets.Select(
        name="Indicateur",
        options=indicateurs_carte,
        value="unemployment_rate",
        width=260
    )

    categorie_distribution = pn.widgets.Select(
        name="Comparer par",
        options={
            "Continent": "continent",
            "Groupe économique": "groupe"
        },
        width=200
    )

    def creer_distribution(donnees, annee, variable, categorie):
        donnees = donnees_annuelles(donnees, annee, [variable])

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucune donnée disponible pour cette sélection.**"
            )

        if categorie == "groupe":
            donnees["categorie"] = donnees["groupe"].map(
                lambda g: (
                    "Non classé" if pd.isna(g)
                    else f"Groupe {int(g)}"
                )
            )
        else:
            donnees["categorie"] = donnees["continent"].fillna(
                "Non renseigné"
            )

        figure = px.box(
            donnees,
            x="categorie",
            y=variable,
            points="outliers",
            hover_name="country_name",
            labels={
                variable: noms_indicateurs[variable],
                "categorie": "Catégorie"
            },
            title=f"{noms_indicateurs[variable]} — {annee}",
            height=450
        )

        effectifs = donnees.groupby("categorie").size()

        texte_effectifs = " · ".join(
            f"{nom} : {nombre}"
            for nom, nombre in effectifs.items()
        )

        return afficher_graphique(
            figure,
            f"**Effectifs :** {texte_effectifs}. "
            "Les points isolés sont conservés dans les données."
        )

    periode_tableau = pn.widgets.IntRangeSlider(
        name="Période",
        start=2018,
        end=2022,
        value=(2018, 2022),
        width=260
    )

    options_tableau = {
        **indicateurs_carte,
        "Groupe économique": "groupe",
        "Couverture cas (%)": "couverture_cas_pct",
        "Couverture décès (%)": "couverture_deces_pct",
        "Couverture restrictions (%)": "couverture_restrictions_pct"
    }

    colonnes_tableau = pn.widgets.MultiChoice(
        name="Colonnes supplémentaires",
        options=options_tableau,
        value=[
            "gdp_growth_annual",
            "unemployment_rate",
            "inflation_cpi",
            "groupe"
        ],
        sizing_mode="stretch_width"
    )

    def creer_tableau(donnees, periode, colonnes):
        donnees = donnees.copy()

        colonnes_selectionnees = [
            "country_name", "year", "continent"
        ] + list(colonnes)

        donnees = (
            donnees.loc[
                donnees["year"].between(*periode),
                colonnes_selectionnees
            ]
            .sort_values(["country_name", "year"])
        )

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucune ligne pour cette sélection.**"
            )

        noms = {
            "country_name": "Pays / territoire",
            "year": "Année",
            "continent": "Continent",
            **{
                colonne: nom
                for nom, colonne in options_tableau.items()
            }
        }

        # Arrondir uniquement l'affichage.
        tableau = pn.widgets.Tabulator(
            donnees.rename(columns=noms).round(2).reset_index(drop=True),
            pagination="local",
            page_size=15,
            show_index=False,
            disabled=True,
            height=450,
            sizing_mode="stretch_width"
        )

        # Exporter les valeurs originales, sans arrondi.
        fichier = io.BytesIO(
            donnees.to_csv(index=False).encode("utf-8-sig")
        )

        export = pn.widgets.FileDownload(
            file=fichier,
            filename="selection_tableau.csv",
            label="Exporter toute la sélection (CSV)",
            button_type="primary"
        )

        return pn.Column(
            f"**{len(donnees)} lignes sélectionnées.** "
            "Les données absentes restent manquantes.",
            tableau,
            export,
            sizing_mode="stretch_width"
        )

    def creer_carte(donnees, annee, variable):
        selection = donnees.copy()

        selection = selection.loc[
            selection["year"].eq(annee)
        ].copy()

        if annee < 2020 and variable in [
            "cas_pm", "deces_pm", "restrictions"
        ]:
            return pn.pane.Markdown(
                "**Les indicateurs COVID concernent 2020–2022.**"
            )

        codes_valides = (
            selection["code"].astype("string")
            .str.fullmatch(r"[A-Z]{3}", na=False)
        )

        donnees = selection.loc[
            codes_valides & selection[variable].notna()
        ].copy()

        if donnees.empty:
            return pn.pane.Markdown(
                "**Aucune donnée cartographiable pour cette sélection.**"
            )

        # Conserver une échelle commune entre les années et sélections.
        valeurs = df_projet[variable].dropna()

        figure = px.choropleth(
            donnees,
            locations="code",
            locationmode="ISO-3",
            color=variable,
            hover_name="country_name",
            hover_data={
                "code": False,
                variable: ":.2f"
            },
            labels={variable: noms_indicateurs[variable]},
            range_color=(
                float(valeurs.min()),
                float(valeurs.max())
            ),
            color_continuous_scale="Viridis",
            projection="natural earth",
            title=f"{noms_indicateurs[variable]} — {annee}"
        )

        figure.update_geos(
            showframe=False,
            showcoastlines=False,
            showcountries=True,
            countrycolor="white",
            showland=True,
            landcolor="#e5e7eb"
        )

        figure.update_layout(
            height=420,
            margin=dict(l=0, r=0, t=55, b=0),
            coloraxis_colorbar=dict(title="Valeur")
        )

        commentaire = (
            f"**{len(selection)} pays/territoires sélectionnés ; "
            f"{len(donnees)} observations avec valeur et code compatible.** "
            "Les zones grises sont hors sélection ou sans valeur affichée. "
            "Certains territoires ne sont pas représentés par ce fond de carte."
        )

        return afficher_graphique(figure, commentaire)

    filtre_pays_global = pn.widgets.MultiChoice(
        name="Pays et territoires — vide = tous",
        options=sorted(df_projet["country_name"].dropna().unique()),
        value=[],
        width=230
    )

    options_groupes = {
        "Tous": "tous",
        "Non classés": "non_classes"
    }

    options_groupes.update({
        f"Groupe {int(g)}": int(g)
        for g in sorted(df_projet["groupe"].dropna().unique())
    })

    filtre_groupe_global = pn.widgets.Select(
        name="Groupe économique",
        options=options_groupes,
        value="tous",
        width=230
    )


    def filtrer(continent, pays, groupe):
        d = df_projet.copy()
        if continent != "Tous":
            d = d.loc[d.continent.eq(continent)]
        if pays:
            d = d.loc[d.country_name.isin(pays)]
        if groupe == "non_classes":
            d = d.loc[d.groupe.isna()]
        elif groupe != "tous":
            d = d.loc[d.groupe.eq(groupe)]
        return d.copy()

    def selection_actuelle():
        return filtrer(filtre_continent.value, filtre_pays_global.value,
                       filtre_groupe_global.value)

    liaisons = []
    def lier(fonction, **filtres_locaux):
        # Chaque fonction reçoit explicitement la table issue des TROIS filtres.
        def actualiser(continent, pays_globaux, groupe_global, **valeurs):
            d = filtrer(continent, pays_globaux, groupe_global)
            return fonction(donnees=d, **valeurs)
        resultat = pn.bind(actualiser, continent=filtre_continent,
            pays_globaux=filtre_pays_global, groupe_global=filtre_groupe_global,
            **filtres_locaux)
        liaisons.append((fonction.__name__, resultat))
        return resultat

    def synchroniser_courbes(event=None):
        disponibles = sorted(selection_actuelle().country_name.dropna().unique())
        retenus = [p for p in choix_pays_evolution.value if p in disponibles]
        choix_pays_evolution.options = disponibles
        choix_pays_evolution.value = retenus or disponibles[:3]

    for w in [filtre_continent, filtre_pays_global, filtre_groupe_global]:
        w.param.watch(synchroniser_courbes, "value")
    synchroniser_courbes()


    def resume_selection(donnees):
        donnees = donnees.copy()

        variables_eco = [
            "gdp_growth_annual",
            "inflation_cpi",
            "unemployment_rate",
            "gdp_per_capita_current_usd"
        ]

        variables_sante = [
            "cas_pm", "deces_pm", "restrictions"
        ]

        pendant = donnees.loc[donnees["year"].ge(2020)]

        valeurs_possibles = (
            len(donnees) * len(variables_eco)
            + len(pendant) * len(variables_sante)
        )

        valeurs_renseignees = (
            donnees[variables_eco].notna().sum().sum()
            + pendant[variables_sante].notna().sum().sum()
        )

        disponibilite = (
            100 * valeurs_renseignees / valeurs_possibles
            if valeurs_possibles else float("nan")
        )

        return pn.FlexBox(
            pn.indicators.Number(
                name="Pays et territoires",
                value=donnees["country_id"].nunique(),
                format="{value:,.0f}",
                font_size="25pt",
                width=190
            ),
            pn.indicators.Number(
                name="Observations pays–année",
                value=len(donnees),
                format="{value:,.0f}",
                font_size="25pt",
                width=210
            ),
            pn.indicators.Number(
                name="Valeurs renseignées",
                value=disponibilite,
                format="{value:.1f} %",
                nan_format="—",
                font_size="25pt",
                width=210
            ),
            sizing_mode="stretch_width"
        )

    def exporter_selection_globale():
        donnees = selection_actuelle()

        return io.BytesIO(
            donnees.to_csv(index=False).encode("utf-8-sig")
        )

    export_global = pn.widgets.FileDownload(
        callback=exporter_selection_globale,
        filename="selection_globale.csv",
        label="Exporter la sélection globale",
        button_type="primary",
        width=250
    )

    bouton_reset = pn.widgets.Button(
        name="Réinitialiser les filtres globaux",
        width=230
    )

    def reinitialiser(event):
        filtre_continent.value = "Tous"
        filtre_pays_global.value = []
        filtre_groupe_global.value = "tous"

    bouton_reset.on_click(reinitialiser)

    guide = """
    ### Utilisation
    1. Sélectionnez un continent, des pays ou un groupe dans la barre latérale.
    2. Ajustez les menus locaux de chaque panneau.
    3. Survolez les graphiques pour lire les valeurs.
    4. Exportez la sélection globale, ou les colonnes et années du tableau détaillé.

    ### Lecture des résultats
    - Les filtres globaux se combinent : une sélection incompatible peut ne contenir aucun pays.
    - Une liste de pays vide signifie « tous les pays admissibles ».
    - Le panneau d'évolution compare les pays choisis dans son menu local.
    - Les écarts sont exprimés en points de pourcentage par rapport à la moyenne 2018–2019.
    - Les données manquantes ne valent pas zéro. Les courbes sont interrompues aux valeurs absentes.
    - Les données COVID concernent uniquement 2020–2022.
    - La disponibilité résume les sept indicateurs sur leurs périodes applicables ; ce n'est pas la couverture quotidienne COVID.
    - Les groupes sont fixes et exploratoires. Leur séparation reste faible.
    - Une corrélation ne prouve pas une causalité.
    """

    def creer_cadre(titre, controles, fonction, **parametres):
        return pn.Card(
            pn.FlexBox(
                *controles,
                sizing_mode="stretch_width"
            ),
            lier(fonction, **parametres),
            title=titre,
            collapsible=False,
            header_background="#17395c",
            header_color="white",
            sizing_mode="stretch_width",
            margin=5
        )

    cadres = [
        creer_cadre(
            "1. Évolution économique",
            [indicateur_evolution, choix_pays_evolution],
            creer_evolution,
            pays=choix_pays_evolution,
            variable=indicateur_evolution
        ),

        creer_cadre(
            "2. Écarts à 2018–2019",
            [indicateur_ecarts, annee_ecarts, nombre_ecarts],
            creer_ecarts,
            variable=indicateur_ecarts,
            annee=annee_ecarts,
            nombre=nombre_ecarts
        ),

        creer_cadre(
            "3. Carte des indicateurs",
            [annee_carte, indicateur_carte],
            creer_carte,
            annee=annee_carte,
            variable=indicateur_carte
        ),

        creer_cadre(
            "4. Santé et économie",
            [annee_relation, x_relation, y_relation],
            creer_relation,
            annee=annee_relation,
            x=x_relation,
            y=y_relation
        ),

        creer_cadre(
            "5. Classement des pays",
            [
                annee_classement,
                variable_classement,
                ordre_classement,
                nombre_classement
            ],
            creer_classement,
            annee=annee_classement,
            variable=variable_classement,
            ordre=ordre_classement,
            nombre=nombre_classement
        ),

        creer_cadre(
            "6. Profils économiques",
            [attributs_groupes],
            creer_profils,
            attributs=attributs_groupes
        ),

        creer_cadre(
            "7. Distribution des valeurs",
            [
                annee_distribution,
                variable_distribution,
                categorie_distribution
            ],
            creer_distribution,
            annee=annee_distribution,
            variable=variable_distribution,
            categorie=categorie_distribution
        ),

        creer_cadre(
            "8. Tableau détaillé",
            [periode_tableau, colonnes_tableau],
            creer_tableau,
            periode=periode_tableau,
            colonnes=colonnes_tableau
        )
    ]

    cadres[1].append(
        pn.pane.Markdown(
            "*Plus grands écarts absolus parmi les données disponibles ; "
            "il ne s'agit pas d'un classement de performance.*"
        )
    )





    colonnes_affichage = pn.widgets.RadioButtonGroup(
        name="Disposition",
        options={
            "Une colonne": 1,
            "Deux colonnes": 2
        },
        value=1,
        button_type="primary"
    )

    grille_finale = pn.GridBox(
        *cadres,
        ncols=1,
        sizing_mode="stretch_width"
    )

    # Le bouton modifie directement le nombre de colonnes.
    colonnes_affichage.link(
        grille_finale,
        value="ncols"
    )

    contenu_final = pn.Column(
        pn.FlexBox(
            colonnes_affichage,
            export_global,
            sizing_mode="stretch_width"
        ),

        pn.Accordion(
            ("Guide d’utilisation", pn.pane.Markdown(guide)),
            active=[],
            sizing_mode="stretch_width"
        ),

        "**Synthèse de la sélection globale — 2018–2022**",
        lier(resume_selection),

        grille_finale,

        "Sources : Banque mondiale "
        "(fichier économique diffusé sur Kaggle) "
        "et Our World in Data.",

        sizing_mode="stretch_width"
    )

    application = pn.template.FastListTemplate(
        title="COVID-19 et trajectoires économiques | 2018–2022",

        sidebar=[
            pn.pane.Markdown("## Filtres globaux"),
            filtre_continent,
            filtre_pays_global,
            filtre_groupe_global,
            bouton_reset
        ],

        main=[contenu_final],

        sidebar_width=260,
        main_max_width="1400px",
        header_background="#17395c",
        accent_base_color="#17395c",
        theme_toggle=False
    )


    if diagnostic:
        return application, dict(continent=filtre_continent, pays=filtre_pays_global,
            groupe=filtre_groupe_global, selection=selection_actuelle, liaisons=liaisons,
            cadres=cadres, export=exporter_selection_globale, reset=reinitialiser,
            pays_courbes=choix_pays_evolution, annee_carte=annee_carte,
            annee_relation=annee_relation, periode_tableau=periode_tableau,
            colonnes_tableau=colonnes_tableau)
    return application


if __name__.startswith("bokeh") or __name__ == "__main__":
    table = pd.read_csv(Path(__file__).with_name("donnees_projet_avec_groupes.csv"),
                        keep_default_na=False, na_values=[""])
    creer_application(table).servable()

