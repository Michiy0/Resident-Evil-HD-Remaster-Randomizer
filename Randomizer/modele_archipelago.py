"""
Modèle au sol des objets Archipelago (09/12/2026, demande de Jojo) : les objets des autres joueurs apparaissent par
terre sous la forme du logo d'Archipelago en 3D (six disques colorés en relief), à peu près de la taille de la boîte
de munitions de fusil.

Fabriqué sur le PC du joueur (arc\\model\\item\\i200p.arc) : notre propre maillage, et l'en-tête, l'os et le matériau
(qui brille) de la boîte de munitions de fusil du jeu du joueur (i018p.arc) ; rien du jeu n'est distribué, le logo est
dessiné ici (aucune image fournie). La DLL emprunte la classe de l'objet 89 (jamais utilisé par le jeu) et réécrit
son chemin de modèle vers i200p.

MOD version 210 (relevé sur i018p, 09/12/2026) : en-tête 0x84 octets (0x08 nb de maillages, 0x0A nb de matériaux,
0x0C nb de sommets, 0x10 nb d'indices, 0x14 nb de triangles, 0x18 taille des sommets ; décalages : 0x24 os, 0x28
groupes, 0x2C noms de matériaux (128 o chacun), 0x30 maillages (0x30 o), 0x34 sommets, 0x38 indices, 0x3C fin ;
0x40 sphère, 0x50 / 0x60 boîte englobante, 0x80 nombre de boîtes par maillage). Un os : sa 2e matrice = échelle S et translation = coin bas de la boîte :
position = entier (0..32767) / 32767 × S + coin. Après les maillages, une boîte de 0x90 o par maillage (sphère, min,
max, repère, centre, demi-côtés). Sommets 0xD877801B de 32 o : position 4 × int16, normale et tangente 4 × uint8
((v - 127) / 127, 4e octet 0xFE), UV (2 × float16), 4 octets nuls, UV de l'éclat, 4 octets nuls. Listes de
triangles (uint16, relatifs au premier sommet du maillage), sens direct.
Formats TEX (version 0x9D) : en-tête 16 octets (largeur = (mot 2 >> 6) & 0x1FFF, hauteur = >> 19, nombre de mipmaps
= mot 2 & 0x3F, format = (mot 3 >> 8) & 0xFF : 0x14 / 0x19 DXT1, 0x18 / 0x1F DXT5), puis la position de chaque mipmap.
"""
import math
import struct

from pathlib import Path

import numpy as np

import modeles_sol as ms

NOM = "i200p"
SOURCE = "i018p"                                   # boîte de munitions de fusil : en-tête, os, matériau
DOSSIER = "model\\item\\i200\\"
FMT_32 = 0xD877801B
FMT_20 = 0xA8FAB018
NOM_APERCU, SOURCE_APERCU = "i200v", "i121v"       # aperçu du « Prendre ? » (arc\\itemv), d'après la batterie de Jill
ECHELLE_APERCU = 2.8                                # les aperçus sont bien plus grands (batterie : ~77 de haut)
# Logo : six disques autour du centre (angle en degrés, couleur), du plus bas au plus haut (l'orange devant)
# couleurs plus vives que celles de l'icône (Jojo, 09/12/2026 : délavées dans les pièces sombres du jeu)
DISQUES = ((210, (255, 235, 70)), (-90, (235, 60, 90)), (-30, (60, 210, 70)), (150, (70, 90, 240)),
           (30, (220, 90, 230)), (90, (255, 140, 40)))
# Jojo, 09/12/2026 (captures en jeu) : un poil trop gros (-20 %) ; empilement de 0,7 par disque trop marqué (logo vu
# penché et décentré par les caméras fixes) -> 0,2 ; couleurs plus franches et matériau mat (le métal reflétait la pièce)
# 2e essai : encore un poil trop gros -> -15 % ; debout : épaisseur 2, relief de 0,3 par disque (de chaque côté)
# 3e essai (Jojo) : effet d'escalier -> mêmes disques qui se recouvrent, mais décalage de 0,05 seulement entre eux
# (invisible ; juste assez pour que les zones recouvertes ne scintillent pas)
RAYON_LOGO, RAYON_DISQUE, EPAISSEUR, MARCHE, SEGMENTS = 7.5, 5.0, 2.0, 0.05, 40
# contour noir (Jojo, 09/12/2026 : « un léger contour noir pour le rendre plus visible ») : anneau noir au bord de
# chaque face, tranche noire ; case 15 de la texture
CONTOUR, CASE_NOIRE, NOIR = 0.45, 15, (12, 12, 14)
BOITE_SOL = 12.0                                    # demi-côté au sol de la boîte englobante
SATURATION = 1.0


# ------------------------------------------------------------------------------------------- DXT
def _565(c):
    return np.stack([((c >> 11) & 31) * 255 // 31, ((c >> 5) & 63) * 255 // 63, (c & 31) * 255 // 31], -1)


def _blocs(img):
    h, w = img.shape[:2]
    return img.reshape(h // 4, 4, w // 4, 4, -1).swapaxes(1, 2).reshape(h // 4 * (w // 4), 16, -1)


def _image(blocs, w, h):
    c = blocs.shape[-1]
    return blocs.reshape(h // 4, w // 4, 4, 4, c).swapaxes(1, 2).reshape(h, w, c)


def decoder_couleur(data, n):
    b = np.frombuffer(data, dtype="<u2", count=n * 4).reshape(n, 4)
    c0, c1 = b[:, 0].astype(np.int32), b[:, 1].astype(np.int32)
    idx = (b[:, 2].astype(np.uint32) | (b[:, 3].astype(np.uint32) << 16))
    p0, p1 = _565(c0), _565(c1)
    quatre = (c0 > c1)[:, None]
    p2 = np.where(quatre, (2 * p0 + p1) // 3, (p0 + p1) // 2)
    p3 = np.where(quatre, (p0 + 2 * p1) // 3, 0)
    pal = np.stack([p0, p1, p2, p3], 1)
    sel = (idx[:, None] >> (2 * np.arange(16))) & 3
    return np.take_along_axis(pal, sel[:, :, None].astype(np.int64), 1)


def decoder_alpha(data, n):
    b = np.frombuffer(data, dtype=np.uint8, count=n * 8).reshape(n, 8).astype(np.int32)
    a0, a1 = b[:, 0], b[:, 1]
    bits = sum(b[:, 2 + k].astype(np.uint64) << np.uint64(8 * k) for k in range(6))
    huit = (a0 > a1)[:, None]
    i = np.arange(1, 7)
    tab8 = np.concatenate([a0[:, None], a1[:, None], (a0[:, None] * (7 - i) + a1[:, None] * i) // 7], 1)
    j = np.arange(1, 5)
    tab6 = np.concatenate([a0[:, None], a1[:, None], (a0[:, None] * (5 - j) + a1[:, None] * j) // 5,
                           np.zeros((len(a0), 1), int), np.full((len(a0), 1), 255)], 1)
    tab = np.where(huit, tab8, tab6)
    sel = ((bits[:, None] >> (np.uint64(3) * np.arange(16, dtype=np.uint64))) & np.uint64(7)).astype(np.int64)
    return np.take_along_axis(tab, sel, 1)


def coder_couleur(blocs):
    """DXT1 (4 couleurs) : extrémités = minimum et maximum le long de l'axe de plus grande étendue."""
    f = blocs[:, :, :3].astype(np.float32)
    moy = f.mean(1, keepdims=True)
    axe = f.max(1) - f.min(1)
    axe = axe / np.maximum(np.linalg.norm(axe, axis=1, keepdims=True), 1e-6)
    proj = ((f - moy) * axe[:, None, :]).sum(2)
    lo = np.take_along_axis(f, proj.argmin(1)[:, None, None].repeat(3, 2), 1)[:, 0]
    hi = np.take_along_axis(f, proj.argmax(1)[:, None, None].repeat(3, 2), 1)[:, 0]

    def en565(p):
        p = np.clip(np.rint(p), 0, 255).astype(np.int32)
        return ((p[:, 0] * 31 + 127) // 255 << 11) | ((p[:, 1] * 63 + 127) // 255 << 5) | ((p[:, 2] * 31 + 127) // 255)
    c0, c1 = en565(hi), en565(lo)
    egal = c0 == c1
    c0 = np.where(egal & (c0 < 0xFFFF), c0 + 1, c0)     # c0 > c1 : mode à 4 couleurs
    c1 = np.where(egal & (c0 == 0xFFFF) & (c1 == 0xFFFF), 0xFFFE, c1)
    inv = c0 < c1
    c0, c1 = np.where(inv, c1, c0), np.where(inv, c0, c1)
    p0, p1 = _565(c0).astype(np.float32), _565(c1).astype(np.float32)
    pal = np.stack([p0, p1, (2 * p0 + p1) / 3, (p0 + 2 * p1) / 3], 1)
    d = ((f[:, :, None, :] - pal[:, None, :, :]) ** 2).sum(3)
    sel = d.argmin(2).astype(np.uint32)
    idx = (sel << (2 * np.arange(16, dtype=np.uint32))).sum(1).astype(np.uint32)
    sortie = np.zeros((len(blocs), 4), dtype="<u2")
    sortie[:, 0], sortie[:, 1] = c0, c1
    sortie[:, 2], sortie[:, 3] = idx & 0xFFFF, idx >> 16
    return sortie.tobytes()


def coder_alpha(valeurs):
    v = valeurs.astype(np.int32)
    a0, a1 = v.max(1), v.min(1)
    a0 = np.where(a0 == a1, np.minimum(a0 + 1, 255), a0)
    a1 = np.where(a0 == a1, a1 - 1, a1)
    i = np.arange(8)
    tab = np.stack([a0, a1] + [(a0 * (7 - k) + a1 * k) // 7 for k in range(1, 7)], 1)
    sel = np.abs(v[:, :, None] - tab[:, None, :]).argmin(2).astype(np.uint64)
    bits = (sel << (np.uint64(3) * np.arange(16, dtype=np.uint64))).sum(1)
    sortie = np.zeros((len(v), 8), dtype=np.uint8)
    sortie[:, 0], sortie[:, 1] = a0, a1
    for k in range(6):
        sortie[:, 2 + k] = (bits >> np.uint64(8 * k)) & np.uint64(0xFF)
    del i
    return sortie


# ------------------------------------------------------------------------------------------- TEX
def lire_tex(d):
    _, b, c = struct.unpack_from("<III", d, 4)
    w, h, mips, fmt = (b >> 6) & 0x1FFF, (b >> 19) & 0x1FFF, b & 0x3F, (c >> 8) & 0xFF
    pos = struct.unpack_from("<I", d, 16)[0]
    n = (w // 4) * (h // 4)
    if fmt in (0x14, 0x19):
        img = decoder_couleur(d[pos:], n)
        img = np.concatenate([img, np.full((n, 16, 1), 255)], 2)
    elif fmt in (0x18, 0x1F):
        b = np.frombuffer(d[pos:], dtype=np.uint8, count=n * 16).reshape(n, 16)
        alpha = decoder_alpha(b[:, :8].tobytes(), n)
        img = np.concatenate([decoder_couleur(b[:, 8:].tobytes(), n), alpha[:, :, None]], 2)
    else:
        raise ValueError(f"format de texture inconnu : {fmt:#x}")
    return w, h, mips, fmt, _image(img.astype(np.uint8), w, h)


def ecrire_tex(d, img):
    """Même en-tête, toutes les mipmaps recalculées depuis img (taille et format d'origine)."""
    _, b, c = struct.unpack_from("<III", d, 4)
    w, h, mips, fmt = (b >> 6) & 0x1FFF, (b >> 19) & 0x1FFF, b & 0x3F, (c >> 8) & 0xFF
    entete = bytearray(d[:16 + 4 * mips])
    donnees, niveau = bytearray(), img.astype(np.float32)
    for m in range(mips):
        struct.pack_into("<I", entete, 16 + 4 * m, len(entete) + len(donnees))
        hh, ww = niveau.shape[:2]
        bloc = niveau
        if hh < 4 or ww < 4:                              # derniers niveaux : un bloc 4×4
            bloc = np.repeat(np.repeat(niveau, max(1, 4 // hh), 0), max(1, 4 // ww), 1)[:4, :4]
        blocs = _blocs(np.clip(np.rint(bloc), 0, 255).astype(np.uint8))
        if fmt in (0x14, 0x19):
            donnees += coder_couleur(blocs)
        else:
            alpha = coder_alpha(blocs[:, :, 3])
            couleur = np.frombuffer(coder_couleur(blocs), dtype=np.uint8).reshape(-1, 8)
            donnees += np.concatenate([alpha, couleur], 1).tobytes()
        if hh > 1 or ww > 1:
            niveau = niveau.reshape(max(hh // 2, 1), hh // max(hh // 2, 1), max(ww // 2, 1), ww // max(ww // 2, 1),
                                    -1).mean((1, 3))
    return bytes(entete) + bytes(donnees)


# ------------------------------------------------------------------------------------------- maillage
def _case_uv(k):
    """Centre de la case k (0..15) de la texture 4 × 4 (une couleur unie par case)."""
    return ((k % 4) + 0.5) / 4, ((k // 4) + 0.5) / 4


def maillage_logo():
    """Sommets [(position, normale, tangente, uv)] et triangles du logo, DEBOUT (Jojo, 09/12/2026 : posé à plat, il
    prenait l'inclinaison de certains emplacements, comme le joyau bleu de la salle à manger) : plan vertical x / y,
    posé sur sa tranche (point le plus bas à y = 0), deux faces (avant +z, arrière -z) pour être vu par toutes les
    caméras fixes. Chaque disque : faces avant et arrière (case k), tour (case 8 + k, plus sombre) ; les disques
    dépassent un peu plus les uns que les autres (relief du logo, l'orange devant)."""
    sommets, triangles = [], []
    hauteur = RAYON_LOGO + RAYON_DISQUE                 # remonte le logo : son bas touche le sol
    for k, (angle, _) in enumerate(DISQUES):
        a = math.radians(angle)
        cx, cy = RAYON_LOGO * math.cos(a), hauteur - RAYON_LOGO * math.sin(a)   # angle -90 = en haut
        demi = EPAISSEUR / 2 + k * MARCHE
        uv_face = _case_uv(k)
        uv_noir = _case_uv(CASE_NOIRE)
        for sens in (1, -1):                           # face avant puis arrière
            centre = len(sommets)
            sommets.append(((cx, cy, sens * demi), (0, 0, sens), (1, 0, 0), uv_face))
            for i in range(SEGMENTS):
                t = 2 * math.pi * i / SEGMENTS
                r = RAYON_DISQUE - CONTOUR
                sommets.append(((cx + r * math.cos(t), cy + r * math.sin(t), sens * demi), (0, 0, sens), (1, 0, 0),
                                uv_face))
            for i in range(SEGMENTS):
                triangles.append((centre, centre + 1 + i, centre + 1 + (i + 1) % SEGMENTS))
            anneau = len(sommets)                      # contour : anneau noir (intérieur, extérieur)
            for i in range(SEGMENTS):
                t = 2 * math.pi * i / SEGMENTS
                for r in (RAYON_DISQUE - CONTOUR, RAYON_DISQUE):
                    sommets.append(((cx + r * math.cos(t), cy + r * math.sin(t), sens * demi), (0, 0, sens),
                                    (1, 0, 0), uv_noir))
            for i in range(SEGMENTS):
                i0, e0 = anneau + 2 * i, anneau + 2 * i + 1
                i1, e1 = anneau + 2 * ((i + 1) % SEGMENTS), anneau + 2 * ((i + 1) % SEGMENTS) + 1
                triangles += [(i0, e0, i1), (i1, e0, e1)]
        tour = len(sommets)
        for i in range(SEGMENTS):
            t = 2 * math.pi * i / SEGMENTS
            n = (math.cos(t), math.sin(t), 0)
            tg = (0, 0, 1)
            for z in (-demi, demi):
                sommets.append(((cx + RAYON_DISQUE * n[0], cy + RAYON_DISQUE * n[1], z), n, tg, uv_noir))
        for i in range(SEGMENTS):
            b0, h0 = tour + 2 * i, tour + 2 * i + 1
            b1, h1 = tour + 2 * ((i + 1) % SEGMENTS), tour + 2 * ((i + 1) % SEGMENTS) + 1
            triangles += [(b0, h0, b1), (b1, h0, h1)]
    # sens direct : normale géométrique dans le sens de la normale du sommet (comme les modèles du jeu)
    pos = np.array([v[0] for v in sommets])
    nor = np.array([v[1] for v in sommets], dtype=float)
    corriges = []
    for a, b, c in triangles:
        g = np.cross(pos[b] - pos[a], pos[c] - pos[a])
        corriges.append((a, b, c) if np.dot(g, nor[a] + nor[b] + nor[c]) >= 0 else (a, c, b))
    return sommets, corriges


def _octets_vecteur(v):
    return bytes(int(round(max(-1.0, min(1.0, x)) * 127 + 127)) for x in v) + b"\xfe"


def construire_mod(gabarit, apercu=False):
    """MOD du logo, à partir d'un modèle du jeu (en-tête, os, groupe, matériaux, entrée de maillage). Au sol : la boîte
    de munitions (sommets de 32 o qui brillent). Aperçu (apercu=True, « Prendre ? ») : la batterie au lithium de Jill
    (arc\\itemv\\i121v, sommets de 20 o, matériau plastique), logo agrandi et centré sur l'origine comme les aperçus."""
    sommets, triangles = maillage_logo()
    if apercu:
        h = max(v[0][1] for v in sommets) / 2
        sommets = [(((p[0]) * ECHELLE_APERCU, (p[1] - h) * ECHELLE_APERCU, p[2] * ECHELLE_APERCU), n, tg, uv)
                   for p, n, tg, uv in sommets]
    pos = np.array([v[0] for v in sommets])
    bmin, bmax = pos.min(0), pos.max(0)
    # Boîte englobante élargie au sol (Jojo, 09/12/2026 : logo debout, 2,5 d'épaisseur, impossible à ramasser à côté
    # d'une bougie à examiner) : zone de ramassage d'un objet ordinaire, le dessin ne change pas. Les positions sont
    # quantifiées dans cette boîte (l'os en reprend le coin), donc rien ne bouge.
    if not apercu:
        bmin = np.minimum(bmin, [-BOITE_SOL, 0.0, -BOITE_SOL])
        bmax = np.maximum(bmax, [BOITE_SOL, 0.0, BOITE_SOL])
    taille = float((bmax - bmin).max())
    centre = (bmin + bmax) / 2
    rayon = float(np.linalg.norm(pos - centre, axis=1).max())
    nmat = struct.unpack_from("<H", gabarit, 0x0A)[0]
    o_os, o_grp, o_mat, o_mesh, o_vb = struct.unpack_from("<5I", gabarit, 0x24)
    ancien_min = struct.unpack_from("<3f", gabarit, 0x50)
    ancienne_echelle = struct.unpack_from("<f", gabarit, o_os + 0x58)[0]
    # sommets
    vb = bytearray()
    for p, n, tg, uv in sommets:
        q = np.clip(np.rint((np.array(p) - bmin) / taille * 32767), 0, 32767).astype(int)
        uvb = np.array(uv, dtype=np.float16).tobytes()
        vb += struct.pack("<4h", *q, 0) + _octets_vecteur(n) + _octets_vecteur(tg) + uvb
        if not apercu:                                  # sommets de 32 o : UV de l'éclat
            vb += b"\0" * 4 + uvb + b"\0" * 4
    ib = b"".join(struct.pack("<3H", *t) for t in triangles)
    nidx = len(triangles) * 3
    # os : échelle et coin (la 2e matrice), longueur
    os_ = bytearray(gabarit[o_os:o_grp])
    for k in range(0, len(os_) - 3, 4):
        v = struct.unpack_from("<f", os_, k)[0]
        if abs(v - ancienne_echelle) < 1e-3:
            struct.pack_into("<f", os_, k, taille)
    k = os_.find(struct.pack("<3f", *ancien_min))
    if k >= 0:
        struct.pack_into("<3f", os_, k, *bmin)
    struct.pack_into("<f", os_, 4, float(np.linalg.norm(bmax - bmin)))
    grp = bytearray(gabarit[o_grp:o_mat])
    struct.pack_into("<4f", grp, 0x10, *centre, rayon)
    noms = gabarit[o_mat:o_mat + 128 * nmat]
    # entrée de maillage : au sol, le maillage 3 de la boîte (32 o qui brillent) ; aperçu, le maillage 4 de la batterie
    # (20 o, matériau 2 « plastic » : octet 5 = matériau << 4)
    no, fmt = (4, FMT_20) if apercu else (3, FMT_32)
    mesh = bytearray(gabarit[o_mesh + no * 0x30:o_mesh + (no + 1) * 0x30])
    assert struct.unpack_from("<I", mesh, 0x14)[0] == fmt, "maillage gabarit inattendu"
    struct.pack_into("<H", mesh, 2, len(sommets))
    struct.pack_into("<IIIII", mesh, 0x0C, 0, 0, fmt, 0, nidx)
    mesh[0x26] = 1
    struct.pack_into("<HH", mesh, 0x28, 0, len(sommets) - 1)
    nmesh_g = struct.unpack_from("<H", gabarit, 0x08)[0]
    boite = bytearray(gabarit[o_mesh + nmesh_g * 0x30:o_mesh + nmesh_g * 0x30 + 0x90])
    struct.pack_into("<4f", boite, 0x10, *centre, rayon)
    struct.pack_into("<4f", boite, 0x20, *bmin, 0)
    struct.pack_into("<4f", boite, 0x30, *bmax, 0)
    struct.pack_into("<12f", boite, 0x40, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0)
    struct.pack_into("<4f", boite, 0x70, *centre, 1)
    struct.pack_into("<4f", boite, 0x80, *((bmax - bmin) / 2), 0)
    entete = bytearray(gabarit[:o_os])
    n_os = o_os
    n_grp = n_os + len(os_)
    n_mat = n_grp + len(grp)
    n_mesh = n_mat + len(noms)
    n_vb = n_mesh + 0x30 + 0x90
    n_ib = n_vb + len(vb)
    n_fin = n_ib + len(ib)
    struct.pack_into("<H", entete, 0x08, 1)
    struct.pack_into("<IIIII", entete, 0x0C, len(sommets), nidx, len(triangles), len(vb), 0)
    struct.pack_into("<I", entete, 0x20, 1)
    # 0x80 : nombre de boîtes englobantes (une par maillage ; 11 dans la boîte de munitions). Recopié tel quel, le jeu
    # lisait 10 boîtes de trop dans les sommets : chargement de la pièce de 40 s à 1 min (Jojo, 09/12/2026).
    struct.pack_into("<I", entete, 0x80, 1)
    struct.pack_into("<7I", entete, 0x24, n_os, n_grp, n_mat, n_mesh, n_vb, n_ib, n_fin)
    struct.pack_into("<4f", entete, 0x40, *centre, rayon)
    struct.pack_into("<4f", entete, 0x50, *bmin, 0)
    struct.pack_into("<4f", entete, 0x60, *bmax, 0)
    del o_vb
    return bytes(entete) + bytes(os_) + bytes(grp) + noms + bytes(mesh) + bytes(boite) + bytes(vb) + ib + b"\0" * 4


def texture_couleurs(w, h):
    """Texture 4 × 4 cases : dessus des disques (cases 0-5), tours plus sombres (cases 8-13)."""
    img = np.zeros((h, w, 4), dtype=np.uint8)
    img[:, :, 3] = 255
    for k, (_, c) in enumerate(DISQUES):
        gris = sum(c) / 3
        vive = [max(0, min(255, gris + (v - gris) * SATURATION)) for v in c]
        for case, f in ((k, 1.0), (8 + k, 0.7)):
            x0, y0 = (case % 4) * w // 4, (case // 4) * h // 4
            img[y0:y0 + h // 4, x0:x0 + w // 4, :3] = [int(v * f) for v in vive]
    x0, y0 = (CASE_NOIRE % 4) * w // 4, (CASE_NOIRE // 4) * h // 4
    img[y0:y0 + h // 4, x0:x0 + w // 4, :3] = NOIR
    return img


# ------------------------------------------------------------------------------------------- archive
def fabriquer(dossier_jeu):
    """Écrit arc\\model\\item\\i200p.arc (sauf si un autre mod a déjà ce fichier). Renvoie le chemin, ou None."""
    item = ms._dossier_item(dossier_jeu)
    cible = item / f"{NOM}.arc"
    if cible.exists() and not ms.est_notre_archive(cible):
        return None
    fichiers = ms.lire_arc(item / f"{SOURCE}.arc")
    contenu = dict(fichiers)
    base = "model\\item\\i018\\i018"
    sortie = []
    for nom, d in fichiers:
        if not nom.startswith(base) or not nom.endswith(".tex"):
            continue
        w, h, _, _, img = lire_tex(d)
        if nom.endswith("_BM.tex"):
            img = texture_couleurs(w, h)
        elif nom.endswith("_NM.tex"):                  # relief plat : la valeur la plus fréquente de la texture
            valeurs, nombres = np.unique(img.reshape(-1, 4), axis=0, return_counts=True)
            img = np.broadcast_to(valeurs[nombres.argmax()], img.shape).copy()
        elif nom.endswith("_MM.tex"):                  # pas de reflet métallique : couleurs mates
            img = np.zeros_like(img)
            img[:, :, 3] = 255
        sortie.append((nom.replace(base, DOSSIER + "i200"), ecrire_tex(d, img)))
    sortie += [(k, v) for k, v in fichiers if not k.startswith(base)]          # cubemap, EmiUV
    mrl = contenu[base + "p.mrl"].replace(base.encode(), (DOSSIER + "i200").encode())
    sortie += [(DOSSIER + "i200p.mrl", mrl), (DOSSIER + "i200p.mod", construire_mod(contenu[base + "p.mod"]))]
    ms.ecrire_arc(cible, sortie)
    try:                                                # aperçu : sans lui, le jeu montre celui de la batterie
        fabriquer_apercu(dossier_jeu, [(k, v) for k, v in sortie if k.startswith(DOSSIER) and k.endswith(".tex")])
    except (OSError, ValueError, KeyError, AssertionError, struct.error):
        pass
    return cible


def fabriquer_apercu(dossier_jeu, textures):
    """Écrit arc\\itemv\\i200v.arc : le logo pour l'aperçu du « Prendre ? » (la DLL renomme i121 en i200 dans la
    table des objets pendant la partie Archipelago). textures : [(nom, données)] du modèle au sol (mêmes noms)."""
    dossier = Path(dossier_jeu) / "nativePC" / "arc" / "itemv"
    cible = dossier / f"{NOM_APERCU}.arc"
    if cible.exists() and not ms.est_notre_archive(cible):
        return None
    fichiers = ms.lire_arc(dossier / f"{SOURCE_APERCU}.arc")
    contenu = dict(fichiers)
    base = "model\\item\\i121\\i121"
    sortie = list(textures)
    sortie += [(k, v) for k, v in fichiers if "CubeMap" in k]
    mrl = contenu[base + "v.mrl"].replace(base.encode(), (DOSSIER + "i200").encode())
    sortie += [(DOSSIER + "i200v.mrl", mrl), (DOSSIER + "i200v.mod", construire_mod(contenu[base + "v.mod"], True))]
    ms.ecrire_arc(cible, sortie)
    return cible


def present(dossier_jeu):
    return (ms._dossier_item(dossier_jeu) / f"{NOM}.arc").exists()


def retirer(dossier_jeu):
    retires = None
    for cible in (ms._dossier_item(dossier_jeu) / f"{NOM}.arc",
                  Path(dossier_jeu) / "nativePC" / "arc" / "itemv" / f"{NOM_APERCU}.arc"):
        if cible.exists() and ms.est_notre_archive(cible):
            cible.unlink()
            retires = retires or cible
    return retires
