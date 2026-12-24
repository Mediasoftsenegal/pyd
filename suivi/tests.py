from pathlib import Path

import openpyxl
from django.contrib.auth.models import User
from django.contrib.staticfiles import finders
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from .importer import ClasseurInvalide, importer_classeur
from .models import Action, Indicateur, ScanQR


def classeur(tmp, actions_entetes=None, lignes=None):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Actions"
    ws.append(actions_entetes or ["ID", "Phase", "Action", "Public cible", "Langue", "Responsable",
                                  "Canal / support", "Statut", "Remarque", *range(1, 19)])
    for l in lignes or []:
        ws.append(l)
    wi = wb.create_sheet("Indicateurs")
    wi.append(["ID", "Objectif", "Indicateur", "Public", "Langue", "Source de vérification",
               "Référence (initiale)", "Cible", "Réalisé"])
    wi.append(["I01", "Obj 1", "Portée", "Grand public", "FR", "Stats", None, 1000, "250"])
    wc = wb.create_sheet("Conformité")
    wc.append(["Exigence", "Source dans le plan", "Statut", "Responsable", "Remarque"])
    wc.append(["Visibilité AECID", "§03", "Conforme", "", ""])
    wp = wb.create_sheet("Publics et canaux")
    wp.append(["Public", "Type", "Langue", "Message", "Canal principal"])
    wp.append(["Jeunes", "Direct", "FR", "Msg", "WhatsApp"])
    wp.append([None])
    wp.append(["Canal", "Langue", "Fréquence", "Statut", "Remarque"])
    wp.append(["Facebook", "FR", "Mensuelle", "Prévu", ""])
    chemin = Path(tmp) / "t.xlsx"
    wb.save(chemin)
    return chemin


class ImportTests(TestCase):
    def setUp(self):
        import tempfile
        self.tmp = tempfile.mkdtemp()

    def test_import_et_mois(self):
        mois = [None] * 18
        mois[1] = "■"
        mois[13] = "x"
        f = classeur(self.tmp, lignes=[["B05", "Phase 2", "Communiqués", "", "FR", "", "", "En cours", "", *mois],
                                       ["D01", "Étape 3", "Sans mois", "", "", "", "", "", ""]])
        r = importer_classeur(f)
        self.assertEqual(r, {"actions": 2, "indicateurs": 1, "exigences": 1, "publics": 1, "canaux": 1})
        self.assertEqual(Action.objects.get(code="B05").mois_liste(), [2, 14])
        self.assertEqual(Action.objects.get(code="B05").statut, "en_cours")
        self.assertEqual(Action.objects.get(code="D01").mois, "")
        self.assertEqual(Indicateur.objects.get(code="I01").taux(), 25)

    def test_colonne_inseree(self):
        """Une colonne ajoutée dans le classeur ne décale pas l'import."""
        entetes = ["ID", "Phase", "Action", "Priorité", "Public cible", "Langue", "Responsable",
                   "Canal / support", "Statut", "Remarque", *range(1, 19)]
        mois = [None] * 18
        mois[0] = "■"
        f = classeur(self.tmp, entetes, [["A01", "P1", "Diagnostic", "Haute", "", "FR", "", "", "", "", *mois]])
        importer_classeur(f)
        a = Action.objects.get(code="A01")
        self.assertEqual((a.titre, a.langue, a.mois), ("Diagnostic", "FR", "1"))

    def test_statut_non_ecrase(self):
        f = classeur(self.tmp, lignes=[["A01", "P1", "Diag", "", "", "", "", "À faire", ""]])
        importer_classeur(f)
        Action.objects.filter(code="A01").update(statut="termine")
        importer_classeur(f)
        self.assertEqual(Action.objects.get(code="A01").statut, "termine")

    def test_colonne_manquante(self):
        f = classeur(self.tmp, ["Code", "Phase"], [["A01", "P1"]])
        with self.assertRaises(ClasseurInvalide):
            importer_classeur(f)
        self.assertEqual(Action.objects.count(), 0)


class VuesTests(TestCase):
    def test_pages_publiques(self):
        for url in ["/fr/", "/es/", "/fr/projet/", "/es/projet/", "/fr/agenda/", "/es/agenda/"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, 'hreflang="es"')
            self.assertContains(r, "wa.me")
            self.assertContains(r, "AECID")
        self.assertContains(self.client.get("/es/"), "wa.me/?text=")
        self.assertContains(self.client.get("/es/"), 'lang="es"')

    def test_racine_vers_fr(self):
        r = self.client.get("/", HTTP_ACCEPT_LANGUAGE="es")
        self.assertRedirects(r, "/fr/", fetch_redirect_response=False)

    def test_scan_qr(self):
        r = self.client.get("/q/?s=affiche")
        self.assertRedirects(r, "/fr/", fetch_redirect_response=False)
        self.assertEqual(ScanQR.objects.get().source, "affiche")
        self.client.get("/q/?s=nom.prenom@exemple.sn Brochure-2")
        self.assertEqual(ScanQR.objects.first().source, "autre")

    def test_suivi_reserve_staff(self):
        self.assertEqual(self.client.get("/fr/suivi/").status_code, 302)
        self.assertEqual(self.client.get("/fr/suivi/qr.svg").status_code, 302)
        User.objects.create_user("staff", password="x", is_staff=True)
        self.client.login(username="staff", password="x")
        self.assertEqual(self.client.get("/fr/suivi/").status_code, 200)
        r = self.client.get("/fr/suivi/qr.svg")
        self.assertEqual(r["Content-Type"], "image/svg+xml")

    def test_import_web_fichier_invalide(self):
        User.objects.create_user("staff", password="x", is_staff=True)
        self.client.login(username="staff", password="x")
        f = SimpleUploadedFile("t.xlsx", b"pas un classeur")
        r = self.client.post("/fr/suivi/", {"fichier": f}, follow=True)
        self.assertContains(r, "Import annulé")


class AdminTests(TestCase):
    def test_pages_admin(self):
        User.objects.create_superuser("admin", "", "x")
        self.client.login(username="admin", password="x")
        ScanQR.objects.create(source="affiche")
        for url in ["/admin/suivi/scanqr/", "/admin/suivi/action/", "/admin/suivi/indicateur/",
                    "/admin/suivi/exigence/", "/admin/suivi/publiccible/", "/admin/suivi/canal/",
                    "/admin/site_bsa/page/", "/admin/site_bsa/formation/", "/fr/suivi/"]:
            self.assertEqual(self.client.get(url).status_code, 200, url)


class ActivitesPubliquesTests(TestCase):
    def test_page_et_accueil(self):
        Action.objects.create(code="B01", phase="Phase 2 : Sensibilisation et promotion", titre="Présentations",
                              statut="termine", mois="1,2")
        Action.objects.create(code="B03", phase="Phase 2 : Sensibilisation et promotion", titre="Publications",
                              titre_es="Publicaciones", statut="en_cours", mois="2,3,4,5")
        Action.objects.create(code="D01", phase="Phase 3", titre="Interne", visible_site=False)
        r = self.client.get("/fr/activites/")
        self.assertContains(r, "Présentations")
        self.assertContains(r, "Mois 2–5")
        self.assertNotContains(r, "Interne")
        self.assertContains(r, "50 %")
        r = self.client.get("/es/activites/")
        self.assertContains(r, "Publicaciones")
        self.assertContains(r, "Fase 2")
        r = self.client.get("/fr/")
        self.assertContains(r, "Déroulement des activités")
        self.assertContains(r, "Publications")
        self.assertContains(r, "/fr/activites/")

    def test_import_masque_c_d(self):
        import tempfile
        f = classeur(tempfile.mkdtemp(), lignes=[["C01", "Ajout", "Revue", "", "", "", "", "", ""],
                                                 ["A01", "P1", "Diag", "", "", "", "", "", ""]])
        importer_classeur(f)
        self.assertFalse(Action.objects.get(code="C01").visible_site)
        self.assertTrue(Action.objects.get(code="A01").visible_site)


class ComptesRendusTests(TestCase):
    def test_pages_comptes_rendus(self):
        for url in ["/fr/comptes-rendus/niaguis-2026-12-05/", "/es/comptes-rendus/coubalan-2026-11-18/"]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200)
            self.assertContains(r, 'class="galerie"')
        self.assertContains(self.client.get("/fr/activites/"), "/fr/comptes-rendus/niaguis-2026-12-05/")
        self.assertContains(self.client.get("/fr/"), "/fr/comptes-rendus/enampor-production-durable-2026-12-11/")
        self.assertContains(self.client.get("/es/comptes-rendus/niaguis-2026-12-05/"), "habilidades para la vida")

    def test_admin_compte_rendu(self):
        from django.contrib.auth.models import User
        self.client.force_login(User.objects.create_superuser("a", "a@x.io", "p"))
        self.assertEqual(self.client.get("/admin/site_bsa/compterendu/").status_code, 200)
        self.assertEqual(self.client.get("/admin/site_bsa/compterendu/1/change/").status_code, 200)

    def test_atelier_enampor(self):
        for url, texte in [("/fr/comptes-rendus/enampor-production-durable-2026-12-11/", "achevé sur une avancée importante"),
                           ("/es/comptes-rendus/enampor-production-durable-2026-12-11/", "concluyó con un avance importante")]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, texte)
            self.assertContains(r, "enampor-notes-ordinateur-640.jpg")
            self.assertEqual(r.content.decode().count("<figure>"), 10)

    def test_partage_sous_chaque_element(self):
        r = self.client.get("/fr/activites/")
        self.assertContains(r, "comptes-rendus%2Fniaguis-2026-12-05%2F")
        self.assertContains(r, 'aria-label="Facebook"')
        r = self.client.get("/fr/comptes-rendus/coubalan-2026-11-18/")
        self.assertContains(r, "comptes-rendus%2Fcoubalan-2026-11-18%2F")

    def test_carrousel_photos_des_activites(self):
        from site_bsa.views import _photos
        d = _photos("fr")
        self.assertEqual(len(d), 7)
        # 2 photos par activité au plus (celles cochées « carrousel »), de la plus récente à la plus ancienne
        self.assertEqual([x["commune"] for x in d[:5]], ["Niaguis – Coubalan", "Enampor", "Fanda", "Fanda", "Niaguis"])
        self.assertEqual(d[0]["fichier"], "formation-niaguis-coubalan-oit")
        self.assertTrue(d[0]["url"].endswith("/comptes-rendus/niaguis-coubalan-sante-travail-2026-12-21/"))
        self.assertEqual(d[1]["fichier"], "enampor-atelier-groupe")
        self.assertEqual(len({x["fichier"] for x in d}), 7)


class PagesLegalesTests(TestCase):
    def test_pages_et_liens_pied_de_page(self):
        for url, texte in [("/fr/confidentialite/", "2008-12"), ("/es/confidentialite/", "Política de privacidad"),
                           ("/fr/conditions-generales/", "Mentions légales"), ("/es/conditions-generales/", "Aviso legal")]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 200, url)
            self.assertContains(r, texte)
            self.assertNotContains(r, "compléter")
        accueil = self.client.get("/es/")
        self.assertContains(accueil, 'href="/es/confidentialite/"')
        self.assertContains(accueil, 'href="/es/conditions-generales/"')

    def test_aucun_cookie_pour_le_public(self):
        for url in ["/fr/", "/fr/confidentialite/", "/es/activites/"]:
            self.assertEqual(dict(self.client.get(url).cookies), {}, url)


class MetaEtBandeauTests(TestCase):
    def test_meta_et_apercu(self):
        for url, image in [("/fr/", "img/og/apercu-fr"), ("/es/agenda/", "img/og/apercu-es"), ("/fr/activites/", "img/og/apercu-fr")]:
            r = self.client.get(url)
            self.assertContains(r, 'property="og:image" content="http://testserver/static/' + image + '.jpg"')
            self.assertTrue(finders.find(image + ".jpg"), image)
            self.assertContains(r, 'name="twitter:card" content="summary_large_image"')
            self.assertNotContains(r, 'name="description" content=""')
        self.assertContains(self.client.get("/es/activites/"), "Calendario y avance")

    def test_compte_rendu_image_de_couverture(self):
        from site_bsa.models import CompteRendu
        from datetime import date
        cr = CompteRendu.objects.create(slug="test-apercu", titre_fr="Test", resume_fr="Un\n\nrésumé", commune="Niaguis",
                                        date=date(2026, 12, 1), publie=True)
        cr.photos.create(fichier="niaguis-salle", legende_fr="Salle")
        r = self.client.get("/fr/comptes-rendus/test-apercu/")
        self.assertContains(r, 'property="og:image" content="http://testserver/static/img/accueil/niaguis-salle.jpg"')
        self.assertContains(r, 'property="og:type" content="article"')
        self.assertContains(r, 'name="description" content="Un résumé"')

    def test_bandeau_absent_pour_l_equipe_connectee(self):
        User.objects.create_user("staff", password="x", is_staff=True)
        self.client.login(username="staff", password="x")
        self.assertNotContains(self.client.get("/fr/"), 'id="bandeau-cookies"')

    def test_bandeau_cookies_sans_cookie(self):
        r = self.client.get("/es/")
        self.assertContains(r, 'id="bandeau-cookies"')
        self.assertContains(r, "Entendido")
        self.assertContains(r, 'href="/es/confidentialite/#cookies"')
        self.assertEqual(dict(r.cookies), {})


class FaviconTests(TestCase):
    def test_liens_et_fichiers(self):
        r = self.client.get("/fr/")
        for f in ["favicon.ico", "favicon-32.png", "favicon-16.png", "apple-touch-icon.png"]:
            self.assertContains(r, "/static/img/favicon/" + f)
            self.assertTrue(finders.find("img/favicon/" + f), f)
        self.assertRedirects(self.client.get("/favicon.ico"), "/static/img/favicon/favicon.ico",
                             status_code=302, fetch_redirect_response=False)
        self.assertContains(self.client.get("/es/"), 'href="/site.webmanifest?l=es"')
        self.assertEqual(self.client.get("/site.webmanifest?l=es").json()["start_url"], "/es/")
        m = self.client.get("/site.webmanifest").json()
        self.assertEqual(m["start_url"], "/fr/")
        self.assertEqual([i["sizes"] for i in m["icons"]], ["192x192", "512x512"])
        for i in m["icons"]:
            self.assertTrue(finders.find(i["src"].removeprefix("/static/")))


class ReferencementTests(TestCase):
    def test_sitemap(self):
        import xml.etree.ElementTree as ET
        from site_bsa.models import CompteRendu
        r = self.client.get("/sitemap.xml")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r["Content-Type"], "application/xml; charset=utf-8")
        ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
        racine = ET.fromstring(r.content)
        locs = [u.find("s:loc", ns).text for u in racine.findall("s:url", ns)]
        # Ordre imposé par le schéma sitemap 0.9 : loc, lastmod, changefreq, priority, puis les
        # balises d'autres espaces de noms (xhtml:link). Sinon Search Console signale des erreurs.
        ordre = ["loc", "lastmod", "changefreq", "priority", "autre"]
        for u in racine.findall("s:url", ns):
            rangs = [ordre.index(e.tag.split("}")[1]) if e.tag.startswith("{%s}" % ns["s"]) else 4 for e in u]
            self.assertEqual(rangs, sorted(rangs), u.find("s:loc", ns).text)
        for loc in ["http://testserver/fr/", "http://testserver/es/", "http://testserver/es/agenda/",
                    "http://testserver/fr/activites/", "http://testserver/es/videos/", "http://testserver/es/confidentialite/"]:
            self.assertIn(loc, locs)
        for cr in CompteRendu.objects.filter(publie=True):
            self.assertIn(f"http://testserver/es/comptes-rendus/{cr.slug}/", locs)
        self.assertFalse([l for l in locs if "/suivi/" in l or "/admin/" in l])
        premiere = racine.find("s:url", ns)
        self.assertEqual({l.get("hreflang") for l in premiere.findall("x:link", ns)}, {"fr", "es", "x-default"})
        for loc in locs:  # toutes les adresses du plan répondent
            self.assertEqual(self.client.get(loc.replace("http://testserver", "")).status_code, 200, loc)

    def test_verification_google(self):
        # Clé Google Search Console : à garder tant que la propriété doit rester vérifiée.
        for url in ["/fr/", "/es/"]:
            self.assertContains(self.client.get(url),
                                '<meta name="google-site-verification" content="blXQVZjAQrCOfm2jIk_e4qN3jcf_thd9B77YtsuWjsA">')

    def test_robots(self):
        r = self.client.get("/robots.txt")
        self.assertEqual(r["Content-Type"], "text/plain; charset=utf-8")
        for ligne in ["Disallow: /admin/", "Disallow: /fr/suivi/", "Disallow: /es/suivi/",
                      "Sitemap: http://testserver/sitemap.xml"]:
            self.assertContains(r, ligne)


class QualiteSiteTests(TestCase):
    PAGES = ["/fr/", "/es/", "/fr/projet/", "/fr/activites/", "/es/agenda/", "/fr/videos/", "/es/videos/", "/fr/confidentialite/",
             "/es/conditions-generales/"]

    def test_page_404_personnalisee(self):
        for url, texte in [("/fr/nexiste-pas/", "Page introuvable"), ("/es/no-existe/", "Página no encontrada")]:
            r = self.client.get(url)
            self.assertEqual(r.status_code, 404)
            self.assertContains(r, texte, status_code=404)
            self.assertContains(r, 'name="robots" content="noindex"', status_code=404)
            self.assertContains(r, "/agenda/", status_code=404)

    def test_images_ont_un_texte_alternatif(self):
        import re
        from site_bsa.models import CompteRendu
        pages = self.PAGES + [f"/fr/comptes-rendus/{c.slug}/" for c in CompteRendu.objects.filter(publie=True)]
        for url in pages:
            html = self.client.get(url).content.decode()
            for img in re.findall(r"<img\b[^>]*>", html):
                self.assertRegex(img, r'alt="[^"]+"', f"{url} : {img[:120]}")
                self.assertRegex(img, r'width="\d+"', f"{url} : {img[:120]}")

    def test_aucun_lien_interne_casse(self):
        import re
        from urllib.parse import urlsplit
        from site_bsa.models import CompteRendu
        a_voir = self.PAGES + [f"/es/comptes-rendus/{c.slug}/" for c in CompteRendu.objects.filter(publie=True)]
        vus = set()
        for page in a_voir:
            html = self.client.get(page).content.decode()
            for lien in re.findall(r'(?:href|src|poster)="([^"#]+)', html) + re.findall(r'([^\s",]+) \d+w', html):
                p = urlsplit(lien)
                if p.netloc and p.netloc != "testserver":
                    continue
                chemin = p.path
                if not chemin or chemin in vus:
                    continue
                vus.add(chemin)
                if chemin.startswith("/static/"):
                    self.assertTrue(finders.find(chemin.removeprefix("/static/")), f"{page} → {chemin}")
                else:
                    code = self.client.get(chemin).status_code
                    self.assertIn(code, (200, 301, 302), f"{page} → {chemin}")
        self.assertGreater(len(vus), 20)

    def test_video_niaguis(self):
        r = self.client.get("/fr/comptes-rendus/niaguis-rencontre-2026-12-08/")
        self.assertContains(r, "Intervention du 1er adjoint au maire de Niaguis")
        # Vidéos passées sur la chaîne YouTube BSA : façade locale, plus de fichier MP4 servi
        self.assertContains(r, 'data-yt="https://www.youtube-nocookie.com/embed/v4O9CZeQ0TA"')
        self.assertContains(r, 'src="/static/video/niaguis-intervention-1er-adjoint.jpg"')
        self.assertNotContains(r, ".mp4")
        self.assertContains(self.client.get("/es/comptes-rendus/niaguis-rencontre-2026-12-08/"),
                            "Intervención del primer teniente de alcalde de Niaguis")

    def test_espace_videos(self):
        from site_bsa.models import CompteRendu, VideoCompteRendu
        r = self.client.get("/fr/videos/")
        self.assertContains(r, "Vidéos des activités")
        self.assertContains(r, 'href="/fr/videos/" aria-current="page"')
        self.assertContains(r, "Décembre 2026")
        self.assertContains(r, "Intervention du 1er adjoint au maire de Niaguis")
        self.assertContains(r, 'href="/fr/comptes-rendus/niaguis-rencontre-2026-12-08/"')
        self.assertContains(r, '"@type":"VideoObject"')
        self.assertContains(r, '"embedUrl":"https://www.youtube-nocookie.com/embed/KCqQwUcrvhI"')
        self.assertContains(r, "Les sources du droit de la santé et de la sécurité au travail")
        self.assertNotContains(r, ".mp4")
        self.assertContains(self.client.get("/es/videos/"), "Vídeos de las actividades")
        self.assertContains(self.client.get("/fr/"), 'href="/fr/videos/"')
        self.assertContains(self.client.get("/fr/comptes-rendus/niaguis-rencontre-2026-12-08/"),
                            "Voir toutes les vidéos")
        # Regroupement : une activité plus ancienne avec deux vidéos passe après, sous son mois
        cr = CompteRendu.objects.create(slug="essai-novembre", date="2026-11-20", commune="Coubalan",
                                        titre_fr="Activité de novembre", resume_fr="Résumé")
        for i in (2, 1):
            VideoCompteRendu.objects.create(compte_rendu=cr, fichier="niaguis-intervention-1er-adjoint",
                                            titre_fr=f"Vidéo {i}", ordre=i)
        html = self.client.get("/fr/videos/").content.decode()
        self.assertLess(html.index("Décembre 2026"), html.index("Novembre 2026"))
        self.assertLess(html.index("Novembre 2026"), html.index("Vidéo 1"))
        self.assertLess(html.index("Vidéo 1"), html.index("Vidéo 2"))
        self.assertEqual(html.count("Activité de novembre</a>"), 1)
        # Une activité non publiée ne montre pas ses vidéos
        cr.publie = False
        cr.save()
        html = self.client.get("/fr/videos/").content.decode()
        for titre in ("Vidéo 1", "Vidéo 2", "Activité de novembre"):
            self.assertNotIn(titre, html)

    def test_videos_youtube(self):
        from site_bsa.models import VideoCompteRendu, youtube_id
        for lien, ident in (("https://youtu.be/CwUAauyLzUs?si=3tGnUh_CQgi96r6_", "CwUAauyLzUs"),
                            ("jwPMOsdcpcE", "jwPMOsdcpcE"),
                            ("https://www.youtube.com/watch?v=aaaaaaaaaa1&t=3", "aaaaaaaaaa1"),
                            ("youtube.com/shorts/bbbbbbbbbb2", "bbbbbbbbbb2"),
                            ("https://m.youtube.com/embed/cccccccccc3", "cccccccccc3"),
                            ("https://www.youtube-nocookie.com/embed/dddddddddd4?rel=0", "dddddddddd4")):
            self.assertEqual(youtube_id(lien), ident, lien)
        for lien in ("https://example.com/watch?v=CwUAauyLzUs", "https://youtu.be/court", "",
                     "https://[youtube.com/watch?v=CwUAauyLzUs"):
            self.assertEqual(youtube_id(lien), "", lien)
        v = VideoCompteRendu(compte_rendu_id=1, youtube="https://youtu.be/abcdefghijk?si=x", titre_fr="T")
        v.clean()
        self.assertEqual(v.youtube, "abcdefghijk")
        from django.core.exceptions import ValidationError
        with self.assertRaises(ValidationError):
            VideoCompteRendu(youtube="https://vimeo.com/1", titre_fr="T").clean()
        with self.assertRaises(ValidationError):
            VideoCompteRendu(titre_fr="T").clean()
        # Les deux vidéos des médias sur Enampor : façade locale, aucun appel à YouTube avant le clic
        url = "/fr/comptes-rendus/enampor-production-durable-2026-12-11/"
        for chemin in (url, "/fr/videos/"):
            html = self.client.get(chemin).content.decode()
            self.assertIn('data-yt="https://www.youtube-nocookie.com/embed/jwPMOsdcpcE"', html)
            self.assertIn('href="https://www.youtube.com/watch?v=CwUAauyLzUs"', html)
            self.assertIn("Source : casa24 tv", html)
            self.assertNotIn("<iframe", html)
            self.assertNotIn('src="https://i.ytimg.com', html)
            self.assertNotIn('src="https://www.youtube', html)
        html = self.client.get("/fr/videos/").content.decode()
        self.assertIn('"embedUrl":"https://www.youtube-nocookie.com/embed/CwUAauyLzUs"', html)
        self.assertIn('"thumbnailUrl":"https://i.ytimg.com/vi/CwUAauyLzUs/hqdefault.jpg"', html)
        self.assertIn("Ouvrir sur YouTube", html)
        with self.assertNumQueries(4):  # vidéos, photos des comptes rendus, menu, audience : fixe quel que soit le nombre de vidéos
            self.client.get("/fr/videos/")
        self.assertNotIn('href="/static/video/.mp4"', html)
        self.assertIn("Comités comunitarios contra la VBG".lower(),
                      self.client.get("/es/videos/").content.decode().lower())
        self.assertContains(self.client.get("/fr/confidentialite/"), "youtube-nocookie.com")
        self.assertContains(self.client.get("/es/confidentialite/"), "youtube-nocookie.com")

    def test_appels_a_l_action(self):
        r = self.client.get("/fr/")
        self.assertContains(r, 'class="btn btn-primaire" href="/fr/agenda/"')
        self.assertContains(self.client.get("/es/projet/"), "Ver las próximas formaciones")


class AudienceTests(TestCase):
    def test_pages_vues_sans_cookie(self):
        from .models import VuePage, VueSource
        self.client.get("/fr/", HTTP_USER_AGENT="Mozilla/5.0", HTTP_REFERER="https://m.facebook.com/story")
        self.client.get("/fr/", HTTP_USER_AGENT="Mozilla/5.0")
        self.client.get("/fr/", HTTP_USER_AGENT="Googlebot/2.1")
        self.client.get("/fr/nexiste-pas/", HTTP_USER_AGENT="Mozilla/5.0")
        r = self.client.get("/es/agenda/", HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(dict(r.cookies), {})
        self.assertEqual(VuePage.objects.get(chemin="/fr/").vues, 2)
        self.assertEqual(VuePage.objects.get(chemin="/es/agenda/").vues, 1)
        self.assertFalse(VuePage.objects.filter(chemin="/fr/nexiste-pas/").exists())
        self.assertEqual(list(VueSource.objects.values_list("source", "vues")), [("facebook.com", 1)])

    def test_equipe_non_comptee_et_tableau_de_bord(self):
        from .models import VuePage
        self.client.get("/fr/", HTTP_USER_AGENT="Mozilla/5.0")
        User.objects.create_user("staff", password="x", is_staff=True)
        self.client.login(username="staff", password="x")
        self.client.get("/fr/", HTTP_USER_AGENT="Mozilla/5.0")
        self.assertEqual(VuePage.objects.get(chemin="/fr/").vues, 1)
        r = self.client.get("/fr/suivi/")
        self.assertContains(r, "Audience du site")
        self.assertContains(r, "<td><a href=\"/fr/\">/fr/</a></td><td>1</td>", html=False)


class FormationEnCoursTests(TestCase):
    def test_formation_niaguis_coubalan_affichee_en_cours(self):
        import datetime
        from unittest import mock
        from site_bsa.models import Formation
        f = Formation.objects.get(titre_fr__startswith="Formation aux compétences professionnelles")
        self.assertEqual((f.date_debut, f.date_fin), (datetime.date(2026, 12, 17), datetime.date(2026, 12, 24)))
        with mock.patch("django.utils.timezone.localdate", return_value=datetime.date(2026, 12, 21)):
            for url, titre in [("/fr/", f.titre_fr), ("/fr/agenda/", f.titre_fr), ("/es/agenda/", f.titre_es)]:
                r = self.client.get(url)
                self.assertContains(r, titre)
                self.assertContains(r, "Niaguis – Coubalan</p>")
            self.assertContains(self.client.get("/es/"), "En curso")
            r = self.client.get("/fr/agenda/")
            self.assertContains(r, "formation-niaguis-coubalan-salle-960.jpg")
            self.assertContains(r, "formation-niaguis-coubalan-oit-960.jpg")


class AfficheTests(TestCase):
    def test_une_affiche_par_langue_pendant_la_periode(self):
        from datetime import date
        from unittest.mock import patch

        for jour, visible in ((date(2026, 12, 25), True), (date(2027, 1, 6), True), (date(2027, 1, 7), False)):
            with patch("site_bsa.affiches.timezone.localdate", return_value=jour):
                fr, es = self.client.get("/fr/"), self.client.get("/es/")
            self.assertEqual("noel-2026-fr" in fr.content.decode(), visible)
            self.assertEqual("noel-2026-es" in es.content.decode(), visible)
            self.assertNotContains(fr, "noel-2026-es")
            self.assertNotContains(es, "noel-2026-fr")

    def test_fichiers_presents(self):
        from site_bsa.affiches import AFFICHES

        for a in AFFICHES:
            for langue in ("fr", "es"):
                for suffixe in (".jpg", ".webp", "-640.jpg", "-640.webp"):
                    chemin = f"img/affiches/{a[langue]['fichier']}{suffixe}"
                    self.assertIsNotNone(finders.find(chemin), chemin)
