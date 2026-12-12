import io
import json
import os
import re
import shutil
import struct
import subprocess
import threading
import tkinter as tk
import traceback
import uuid
import zipfile
import zlib
from tkinter import filedialog
import customtkinter as ctk
import minecraft_launcher_lib as mll
import requests

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except Exception:
    Image = None
    ImageTk = None
    HAS_PIL = False

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

DEFAULT_MODRINTH_DOCS = "https://docs.modrinth.com/api/"
DEFAULT_CURSEFORGE_DOCS = "https://docs.curseforge.com/rest-api/#getting-started"
MODRINTH_API_BASE = "https://api.modrinth.com/v2"
CURSEFORGE_API_BASE = "https://api.curseforge.com/v1"

FABRIC_META_BASE = "https://meta.fabricmc.net/v2"
FABRIC_MAVEN_BASE = "https://maven.fabricmc.net"
QUILT_META_BASE = "https://meta.quiltmc.org/v3"
QUILT_MAVEN_BASE = "https://maven.quiltmc.org/repository/release"
NEOFORGE_API_URL = "https://maven.neoforged.net/api/maven/versions/releases/net/neoforged/neoforge"

LOADER_TO_CF_TYPE = {
    "forge": 1,
    "cauldron": 2,
    "liteloader": 3,
    "fabric": 4,
    "quilt": 5,
    "neoforge": 6,
}

LANGUAGES = {
    "ar": {
        "title": "Prism-Style Minecraft Launcher",
        "username": "اسم اللاعب:",
        "instance": "النسخة:",
        "play": "PLAY / تشغيل اللعبة",
        "install_loader": "تثبيت اللودر فقط",
        "tab_instances": "النسخ والإصدارات",
        "tab_switcher": "محول التصرف والأبعاد",
        "tab_skins": "نظام السكنات والحقن",
        "tab_mods": "المودات",
        "tab_respacks": "ريسورس باك",
        "tab_shaders": "شيدرز",
        "tab_settings": "الإعدادات واللغات",
        "ready": "جاهز",
        "search": "بحث",
        "popular_prefix": "الأشهر",
        "download": "تحميل للنسخة",
        "suggestions": "توقعات أثناء الكتابة:",
        "log_title": "سجل اللعبة والعمليات (Colored Game & Launcher Log)",
        "clear_log": "مسح اللوق",
        "copy_log": "نسخ اللوق",
        "save_settings": "حفظ الإعدادات",
        "language_label": "لغة الواجهة (Language):",
        "type_mod": "مودات",
        "type_respack": "ريسورس باك",
        "type_shader": "شيدرز",
        "ph_mod": "ابحث عن مود (Sodium, Create, Lithium...)",
        "ph_respack": "ابحث عن ريسورس باك (Faithful, Fresh Animations...)",
        "ph_shader": "ابحث عن شيدر (Iris, Complementary, BSL...)",
    },
    "en": {
        "title": "Prism-Style Minecraft Launcher",
        "username": "Username:",
        "instance": "Instance:",
        "play": "PLAY / Launch",
        "install_loader": "Install Loader",
        "tab_instances": "Instances & Versions",
        "tab_switcher": "Behavior & Dimension",
        "tab_skins": "Skins & Injector",
        "tab_mods": "Mods",
        "tab_respacks": "Resource Packs",
        "tab_shaders": "Shaders",
        "tab_settings": "Settings & Language",
        "ready": "Ready",
        "search": "Search",
        "popular_prefix": "Popular",
        "download": "Download",
        "suggestions": "Live Suggestions:",
        "log_title": "Colored Game & Launcher Log",
        "clear_log": "Clear Log",
        "copy_log": "Copy Log",
        "save_settings": "Save Settings",
        "language_label": "Interface Language:",
        "type_mod": "Mods",
        "type_respack": "Resource Packs",
        "type_shader": "Shaders",
        "ph_mod": "Search mods (Sodium, Create, Lithium...)",
        "ph_respack": "Search resource packs (Faithful, Fresh Animations...)",
        "ph_shader": "Search shaders (Iris, Complementary, BSL...)",
    },
    "fr": {
        "title": "Prism-Style Minecraft Launcher",
        "username": "Pseudo :",
        "instance": "Instance :",
        "play": "PLAY / Lancer",
        "install_loader": "Installer Loader",
        "tab_instances": "Instances & Versions",
        "tab_switcher": "Comportement & Dimensions",
        "tab_skins": "Skins & Injection",
        "tab_mods": "Mods",
        "tab_respacks": "Packs de Ressources",
        "tab_shaders": "Shaders",
        "tab_settings": "Paramètres & Langue",
        "ready": "Prêt",
        "search": "Rechercher",
        "popular_prefix": "Populaires",
        "download": "Télécharger",
        "suggestions": "Suggestions en direct :",
        "log_title": "Journal Coloré du Jeu et du Launcher",
        "clear_log": "Effacer",
        "copy_log": "Copier",
        "save_settings": "Enregistrer",
        "language_label": "Langue de l'interface :",
        "type_mod": "Mods",
        "type_respack": "Packs de Ressources",
        "type_shader": "Shaders",
        "ph_mod": "Rechercher des mods (Sodium, Create, Lithium...)",
        "ph_respack": "Rechercher des packs (Faithful, Fresh Animations...)",
        "ph_shader": "Rechercher des shaders (Iris, Complementary, BSL...)",
    },
    "es": {
        "title": "Prism-Style Minecraft Launcher",
        "username": "Usuario:",
        "instance": "Instancia:",
        "play": "PLAY / Jugar",
        "install_loader": "Instalar Loader",
        "tab_instances": "Instancias y Versiones",
        "tab_switcher": "Conducta y Dimensiones",
        "tab_skins": "Skins e Inyección",
        "tab_mods": "Mods",
        "tab_respacks": "Packs de Recursos",
        "tab_shaders": "Shaders",
        "tab_settings": "Ajustes e Idioma",
        "ready": "Listo",
        "search": "Buscar",
        "popular_prefix": "Populares",
        "download": "Descargar",
        "suggestions": "Sugerencias al escribir:",
        "log_title": "Registro de Juego y Launcher",
        "clear_log": "Limpiar",
        "copy_log": "Copiar",
        "save_settings": "Guardar Ajustes",
        "language_label": "Idioma de interfaz:",
        "type_mod": "Mods",
        "type_respack": "Packs de Recursos",
        "type_shader": "Shaders",
        "ph_mod": "Buscar mods (Sodium, Create, Lithium...)",
        "ph_respack": "Buscar packs de recursos...",
        "ph_shader": "Buscar shaders...",
    },
    "de": {
        "title": "Prism-Style Minecraft Launcher",
        "username": "Spielername:",
        "instance": "Instanz:",
        "play": "PLAY / Starten",
        "install_loader": "Loader installieren",
        "tab_instances": "Instanzen & Versionen",
        "tab_switcher": "Verhalten & Dimensionen",
        "tab_skins": "Skins & Injektor",
        "tab_mods": "Mods",
        "tab_respacks": "Ressourcenpakete",
        "tab_shaders": "Shader",
        "tab_settings": "Einstellungen & Sprache",
        "ready": "Bereit",
        "search": "Suchen",
        "popular_prefix": "Beliebt",
        "download": "Herunterladen",
        "suggestions": "Live-Vorschläge:",
        "log_title": "Farbiges Spiel- & Launcher-Log",
        "clear_log": "Leeren",
        "copy_log": "Kopieren",
        "save_settings": "Speichern",
        "language_label": "Sprache:",
        "type_mod": "Mods",
        "type_respack": "Ressourcenpakete",
        "type_shader": "Shader",
        "ph_mod": "Nach Mods suchen (Sodium, Create, Lithium...)",
        "ph_respack": "Nach Ressourcenpaketen suchen...",
        "ph_shader": "Nach Shadern suchen...",
    },
}

LANG_DISPLAY_NAMES = {
    "ar": "العربية (AR)",
    "en": "English (EN)",
    "fr": "Français (FR)",
    "es": "Español (ES)",
    "de": "Deutsch (DE)",
}

CONTENT_TYPES = {
    "mod": {
        "label_key": "type_mod",
        "ph_key": "ph_mod",
        "folder": "mods",
        "modrinth_facet": "mod",
        "cf_class_id": 6,
    },
    "resourcepack": {
        "label_key": "type_respack",
        "ph_key": "ph_respack",
        "folder": "resourcepacks",
        "modrinth_facet": "resourcepack",
        "cf_class_id": 12,
    },
    "shader": {
        "label_key": "type_shader",
        "ph_key": "ph_shader",
        "folder": "shaderpacks",
        "modrinth_facet": "shader",
        "cf_class_id": 6552,
    },
}

SKIN_TEXTURE_PATHS = (
    "assets/minecraft/textures/entity/player/wide/steve.png",
    "assets/minecraft/textures/entity/player/slim/alex.png",
    "assets/minecraft/textures/entity/steve.png",
    "assets/minecraft/textures/entity/alex.png",
)


def safe_str(val, fallback: str = "") -> str:
    if val is None:
        return fallback
    return str(val)


def clean_username(name: str) -> str:
    filtered = re.sub(r"[^A-Za-z0-9_]", "", safe_str(name).strip())
    if len(filtered) < 3:
        filtered = (filtered + "Player_Dev")[:6]
    return filtered[:16]


def make_solid_png_skin(rgba: tuple[int, int, int, int]) -> bytes:
    width, height = 64, 64
    r, g, b, a = rgba
    row = bytes([r, g, b, a]) * width
    raw_data = b"".join(b"\x00" + row for _ in range(height))

    def chunk(ctype: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(ctype + data) & 0xFFFFFFFF
        return struct.pack("!I", len(data)) + ctype + data + struct.pack("!I", crc)

    ihdr = struct.pack("!IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw_data, level=6)
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")


BUILT_IN_SKINS = {
    "BuiltIn_Cobalt_Blue.png": (30, 144, 255, 255),
    "BuiltIn_Emerald_Green.png": (46, 204, 113, 255),
    "BuiltIn_Crimson_Red.png": (231, 76, 60, 255),
    "BuiltIn_Gold_Amber.png": (241, 196, 15, 255),
}


def maven_name_to_path(maven_coord: str) -> str:
    coord = safe_str(maven_coord).strip()
    parts = coord.split(":")
    if len(parts) < 3 or not parts[0] or not parts[1] or not parts[2]:
        raise ValueError(f"صيغة Maven غير صالحة: {coord}")
    group, artifact, version = parts[0], parts[1], parts[2]
    classifier = parts[3] if len(parts) >= 4 and parts[3] else None
    group_path = group.replace(".", "/")
    fname = f"{artifact}-{version}-{classifier}.jar" if classifier else f"{artifact}-{version}.jar"
    return f"{group_path}/{artifact}/{version}/{fname}"


def fetch_supported_fabric_versions() -> list[str]:
    resp = requests.get(f"{FABRIC_META_BASE}/versions/game", timeout=20)
    resp.raise_for_status()
    data = resp.json() or []
    ids = []
    for item in data:
        if isinstance(item, dict):
            ver_id = safe_str(item.get("version")).strip()
            if ver_id:
                ids.append(ver_id)
    return ids


def _find_existing_loader_version_id(mc_dir: str, prefix_tokens: tuple[str, ...]) -> str:
    versions_dir = os.path.join(mc_dir, "versions")
    if not os.path.exists(versions_dir):
        return ""
    for entry in sorted(os.listdir(versions_dir), reverse=True):
        full_path = os.path.join(versions_dir, entry, f"{entry}.json")
        low = entry.lower()
        if os.path.exists(full_path) and any(tok in low for tok in prefix_tokens):
            return entry
    return ""


def _download_meta_loader_profile(
    mc_ver: str,
    mc_dir: str,
    meta_base: str,
    default_maven: str,
    loader_title: str,
    cb: dict,
) -> str:
    if cb.get("setStatus"):
        cb["setStatus"](f"التحقق من دعم {loader_title} للإصدار {mc_ver}...")

    loaders_resp = requests.get(f"{meta_base}/versions/loader/{mc_ver}", timeout=20)
    if loaders_resp.status_code == 404:
        raise RuntimeError(
            f"الإصدار {mc_ver} غير مدعوم على خوادم {loader_title} الرسمية حالياً. اختر إصداراً مدعوماً من القائمة."
        )
    loaders_resp.raise_for_status()
    loaders_data = loaders_resp.json() or []
    if not loaders_data:
        raise RuntimeError(
            f"لا يوجد إصدار {loader_title} متاح لماينكرافت {mc_ver} على الخادم الرسمي."
        )

    loader_versions = [
        safe_str(item.get("loader", {}).get("version")).strip()
        for item in loaders_data
        if isinstance(item, dict) and safe_str(item.get("loader", {}).get("version")).strip()
    ]
    if not loader_versions:
        raise RuntimeError(f"تعذر تحديد رقم إصدار {loader_title} Loader.")

    inst_resp = requests.get(f"{meta_base}/versions/installer", timeout=20)
    inst_resp.raise_for_status()
    inst_data = inst_resp.json() or []
    installer_versions = [
        safe_str(item.get("version")).strip()
        for item in inst_data
        if isinstance(item, dict) and safe_str(item.get("version")).strip()
    ]
    if not installer_versions:
        raise RuntimeError(f"تعذر جلب إصدار مثبت {loader_title} الرسمي.")

    profile_json = None
    chosen_loader_ver = ""
    last_404_url = ""

    for i_ver in installer_versions[:8]:
        for l_ver in loader_versions[:15]:
            profile_url = f"{meta_base}/versions/loader/{mc_ver}/{l_ver}/{i_ver}/profile/json"
            if cb.get("setStatus"):
                cb["setStatus"](f"جلب ملف تعريف {loader_title} ({l_ver} / {i_ver})...")
            prof_resp = requests.get(profile_url, timeout=20)
            if prof_resp.status_code == 200:
                profile_json = prof_resp.json()
                chosen_loader_ver = l_ver
                break
            if prof_resp.status_code == 404:
                last_404_url = profile_url
            else:
                prof_resp.raise_for_status()
        if profile_json is not None:
            break

    if profile_json is None:
        raise RuntimeError(
            f"تعريف ملف {loader_title} غير متوفر للإصدار {mc_ver} على الخادم ({last_404_url})."
        )

    version_id = (
        safe_str(profile_json.get("id")).strip()
        or f"{loader_title.lower()}-loader-{chosen_loader_ver}-{mc_ver}"
    )

    ver_dir = os.path.join(mc_dir, "versions", version_id)
    os.makedirs(ver_dir, exist_ok=True)
    with open(os.path.join(ver_dir, f"{version_id}.json"), "w", encoding="utf-8") as f:
        json.dump(profile_json, f, indent=2)

    libs = profile_json.get("libraries") or []
    total_libs = max(1, len(libs))
    if cb.get("setMax"):
        cb["setMax"](total_libs)

    libs_root = os.path.join(mc_dir, "libraries")
    for idx, lib in enumerate(libs, start=1):
        if not isinstance(lib, dict):
            continue
        name = safe_str(lib.get("name")).strip()
        if not name:
            continue
        base_url = (safe_str(lib.get("url")).strip() or f"{default_maven}/").rstrip("/")
        rel_path = maven_name_to_path(name)
        target_file = os.path.join(libs_root, rel_path.replace("/", os.sep))
        if not os.path.exists(target_file):
            os.makedirs(os.path.dirname(target_file), exist_ok=True)
            jar_resp = requests.get(f"{base_url}/{rel_path}", timeout=30)
            jar_resp.raise_for_status()
            with open(target_file, "wb") as jf:
                jf.write(jar_resp.content)
        if cb.get("setStatus"):
            cb["setStatus"](f"مكتبات {loader_title} ({idx}/{total_libs}): {name}")
        if cb.get("setProgress"):
            cb["setProgress"](idx)

    return version_id


def install_fabric_loader(mc_ver: str, mc_dir: str, cb: dict) -> str:
    if hasattr(mll, "fabric") and hasattr(mll.fabric, "install_fabric"):
        try:
            if cb.get("setStatus"):
                cb["setStatus"](f"تثبيت Fabric عبر المكتبة الرسمية للإصدار {mc_ver}...")
            mll.fabric.install_fabric(mc_ver, mc_dir, callback=cb)
            found = _find_existing_loader_version_id(mc_dir, ("fabric-loader",))
            if found:
                return found
        except Exception:
            pass
    return _download_meta_loader_profile(
        mc_ver, mc_dir, FABRIC_META_BASE, FABRIC_MAVEN_BASE, "Fabric", cb
    )


def install_quilt_loader(mc_ver: str, mc_dir: str, cb: dict) -> str:
    if hasattr(mll, "quilt") and hasattr(mll.quilt, "install_quilt"):
        try:
            if cb.get("setStatus"):
                cb["setStatus"](f"تثبيت Quilt عبر المكتبة الرسمية للإصدار {mc_ver}...")
            mll.quilt.install_quilt(mc_ver, mc_dir, callback=cb)
            found = _find_existing_loader_version_id(mc_dir, ("quilt-loader",))
            if found:
                return found
        except Exception:
            pass
    return _download_meta_loader_profile(
        mc_ver, mc_dir, QUILT_META_BASE, QUILT_MAVEN_BASE, "Quilt", cb
    )


def install_forge_loader(mc_ver: str, mc_dir: str, cb: dict) -> str:
    if not (hasattr(mll, "forge") and hasattr(mll.forge, "find_forge_version")):
        raise RuntimeError("وحدة Forge غير متوفرة في نسخة minecraft-launcher-lib المثبتة.")
    if cb.get("setStatus"):
        cb["setStatus"](f"البحث عن إصدار Forge متوافق مع {mc_ver}...")
    forge_ver = mll.forge.find_forge_version(mc_ver)
    if not forge_ver:
        raise RuntimeError(f"لا يوجد إصدار Forge متوافق مع ماينكرافت {mc_ver}.")
    if cb.get("setStatus"):
        cb["setStatus"](f"تثبيت Forge ({forge_ver})...")
    installed = mll.forge.install_forge_version(safe_str(forge_ver), mc_dir, callback=cb)
    return safe_str(installed).strip() or f"{mc_ver}-forge-{forge_ver}"


def install_neoforge_loader(mc_ver: str, mc_dir: str, cb: dict) -> str:
    if hasattr(mll, "neoforge") and hasattr(mll.neoforge, "install_neoforge"):
        if cb.get("setStatus"):
            cb["setStatus"](f"تثبيت NeoForge للإصدار {mc_ver}...")
        installed = mll.neoforge.install_neoforge(mc_ver, mc_dir, callback=cb)
        if installed:
            return safe_str(installed).strip()

    if cb.get("setStatus"):
        cb["setStatus"](f"جلب قائمة إصدارات NeoForge الرسمية لـ {mc_ver}...")
    resp = requests.get(NEOFORGE_API_URL, timeout=20)
    resp.raise_for_status()
    all_nf = resp.json().get("versions") or []
    parts = mc_ver.split(".")
    prefix = f"{parts[1]}.{parts[2]}." if len(parts) >= 3 else ""
    matching = [v for v in all_nf if prefix and safe_str(v).startswith(prefix)]
    if not matching:
        raise RuntimeError(
            f"لا يتوفر إصدار NeoForge متوافق مع {mc_ver} أو يتطلب تحديث minecraft-launcher-lib."
        )
    latest_nf = matching[-1]
    raise RuntimeError(
        f"تم العثور على NeoForge {latest_nf}، لكن نسخة minecraft-launcher-lib الحالية لا تدعم تثبيته تلقائياً. حدّث المكتبة عبر: pip install -U minecraft-launcher-lib"
    )


class PrismLauncherClone(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.root_dir = os.path.dirname(os.path.abspath(__file__))
        self.instances_dir = os.path.join(self.root_dir, "instances")
        self.skins_dir = os.path.join(self.root_dir, "skins")
        self.icons_cache_dir = os.path.join(self.root_dir, "icons_cache")
        self.backups_dir = os.path.join(self.root_dir, "skin_backups")
        self.config_file = os.path.join(self.root_dir, "launcher_config.json")
        os.makedirs(self.instances_dir, exist_ok=True)
        os.makedirs(self.skins_dir, exist_ok=True)
        os.makedirs(self.icons_cache_dir, exist_ok=True)
        os.makedirs(self.backups_dir, exist_ok=True)

        self.config = self._load_config()
        self.lang = safe_str(self.config.get("language"), "ar")
        if self.lang not in LANGUAGES:
            self.lang = "ar"

        self.title(self._tr("title"))
        self.geometry("980x780")
        self.minsize(860, 640)

        self.versions_cache = []
        self.fabric_supported_versions: list[str] = []
        self.instances = self.config["instances"]
        self.busy = False

        self._photo_cache: dict[str, object] = {}
        self._suggest_after_id = None
        self._popular_loaded_types: set[str] = set()

        self._ensure_built_in_skins()
        self._init_default_instance()
        self._build_ui()
        self._refresh_instances_ui()
        self._refresh_skins_ui()

        if not HAS_PIL:
            self._append_log(
                "مكتبة Pillow غير مثبتة؛ سيتم عرض أيقونات بديلة. لتفعيل الصور: pip install pillow",
                "warn",
            )
        self._append_log("تم تشغيل اللانشر ونظام الحقن المستقل جاهز.", "info")
        threading.Thread(target=self._fetch_versions, daemon=True).start()
        threading.Thread(target=self._search_content, args=("mod", True), daemon=True).start()

    def _tr(self, key: str) -> str:
        pack = LANGUAGES.get(self.lang) or LANGUAGES["ar"]
        return pack.get(key) or LANGUAGES["ar"].get(key) or key

    def _ensure_built_in_skins(self):
        for fname, rgba in BUILT_IN_SKINS.items():
            fpath = os.path.join(self.skins_dir, safe_str(fname))
            if not os.path.exists(fpath):
                with open(fpath, "wb") as f:
                    f.write(make_solid_png_skin(rgba))

    def _load_config(self) -> dict:
        base = {
            "language": "ar",
            "username": "Player_Dev",
            "ram_gb": 4,
            "modrinth_docs_url": DEFAULT_MODRINTH_DOCS,
            "curseforge_docs_url": DEFAULT_CURSEFORGE_DOCS,
            "curseforge_api_key": "",
            "selected_instance": "Default_1.21.4",
            "selected_skin": "BuiltIn_Cobalt_Blue.png",
            "skin_model": "wide",
            "auto_inject_skin": True,
            "behavior_mode": "Normal (Survival)",
            "target_dimension": "Overworld",
            "instances": {},
        }
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        base.update(loaded)
            except Exception:
                pass
        if not isinstance(base.get("instances"), dict):
            base["instances"] = {}
        return base

    def _save_config(self):
        self.config["language"] = self.lang
        self.config["instances"] = self.instances
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _init_default_instance(self):
        if not self.instances:
            name = "Default_1.21.4"
            self.instances[name] = {
                "version": "1.21.4",
                "loader": "Vanilla",
                "installed_launch_id": "",
                "ram_gb": int(self.config.get("ram_gb", 4) or 4),
                "behavior_mode": safe_str(self.config.get("behavior_mode"), "Normal (Survival)"),
                "target_dimension": safe_str(self.config.get("target_dimension"), "Overworld"),
            }
            self.config["selected_instance"] = name
            self._get_mc_dir(name)
            self._save_config()

    def _selected_instance_name(self) -> str:
        chosen = safe_str(self.top_instance_menu.get()).strip() if hasattr(self, "top_instance_menu") else ""
        if chosen and chosen in self.instances:
            return chosen
        cur = safe_str(self.config.get("selected_instance")).strip()
        if cur and cur in self.instances:
            return cur
        keys = [safe_str(k).strip() for k in self.instances.keys() if safe_str(k).strip()]
        return keys[0] if keys else "Default_1.21.4"

    def _get_mc_dir(self, inst_name: str) -> str:
        clean_inst = re.sub(r"[^A-Za-z0-9_.-]", "_", safe_str(inst_name).strip()) or "Default_1.21.4"
        mc_dir = os.path.join(safe_str(self.instances_dir), clean_inst, "minecraft")
        os.makedirs(os.path.join(mc_dir, "mods"), exist_ok=True)
        os.makedirs(os.path.join(mc_dir, "resourcepacks"), exist_ok=True)
        os.makedirs(os.path.join(mc_dir, "shaderpacks"), exist_ok=True)
        os.makedirs(os.path.join(mc_dir, "datapacks"), exist_ok=True)
        return mc_dir

    # ==================== نظام الحقن المستقل للسكنات ====================
    def _inject_skin_independently(self, mc_dir: str, mc_ver: str) -> tuple[bool, str]:
        skin_name = safe_str(self.config.get("selected_skin")).strip()
        if not skin_name:
            return False, "لم يتم اختيار سكن."
        skin_path = os.path.join(safe_str(self.skins_dir), skin_name)
        if not os.path.exists(skin_path):
            return False, f"ملف السكن غير موجود: {skin_name}"

        with open(skin_path, "rb") as sf:
            skin_bytes = sf.read()

        model = safe_str(self.config.get("skin_model"), "wide").strip().lower()
        injected_targets = []

        # 1) حقن مسارات النسيج المباشرة داخل مجلد assets المحلي للنسخة
        for rel_tex in SKIN_TEXTURE_PATHS:
            target_file = os.path.join(mc_dir, rel_tex.replace("/", os.sep))
            backup_file = os.path.join(
                self.backups_dir,
                re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(mc_dir)) + "_" + rel_tex.replace("/", "_"),
            )
            if os.path.exists(target_file) and not os.path.exists(backup_file):
                try:
                    shutil.copy2(target_file, backup_file)
                except Exception:
                    pass
            try:
                os.makedirs(os.path.dirname(target_file), exist_ok=True)
                with open(target_file, "wb") as tf:
                    tf.write(skin_bytes)
                injected_targets.append(rel_tex)
            except Exception:
                pass

        # 2) حقن السكن داخل ملف client.jar الخاص بالنسخة مع حفظ نسخة احتياطية
        jar_path = os.path.join(mc_dir, "versions", mc_ver, f"{mc_ver}.jar")
        if os.path.exists(jar_path):
            jar_backup = os.path.join(self.backups_dir, f"{mc_ver}_client_orig.jar")
            if not os.path.exists(jar_backup):
                try:
                    shutil.copy2(jar_path, jar_backup)
                except Exception:
                    pass

            temp_jar = jar_path + ".inject_tmp"
            target_jar_entries = set(SKIN_TEXTURE_PATHS)
            if model == "slim":
                target_jar_entries.add("assets/minecraft/textures/entity/player/wide/steve.png")
            else:
                target_jar_entries.add("assets/minecraft/textures/entity/player/slim/alex.png")

            try:
                with zipfile.ZipFile(jar_path, "r") as zin, zipfile.ZipFile(
                    temp_jar, "w", zipfile.ZIP_DEFLATED
                ) as zout:
                    written = set()
                    for item in zin.infolist():
                        data = zin.read(item.filename)
                        if item.filename in target_jar_entries:
                            zout.writestr(item, skin_bytes)
                            written.add(item.filename)
                        else:
                            zout.writestr(item, data)
                    for extra_path in target_jar_entries - written:
                        zout.writestr(extra_path, skin_bytes)

                os.replace(temp_jar, jar_path)
                injected_targets.append(f"{mc_ver}.jar")
            except Exception as exc:
                if os.path.exists(temp_jar):
                    try:
                        os.remove(temp_jar)
                    except Exception:
                        pass
                return False, f"تعذر حقن ملف JAR: {exc}"

        return True, f"تم حقن السكن '{skin_name}' ({model}) في {len(injected_targets)} مسار."

    def _restore_skin_backup(self, mc_dir: str, mc_ver: str) -> str:
        restored = 0
        jar_path = os.path.join(mc_dir, "versions", mc_ver, f"{mc_ver}.jar")
        jar_backup = os.path.join(self.backups_dir, f"{mc_ver}_client_orig.jar")
        if os.path.exists(jar_backup) and os.path.exists(jar_path):
            shutil.copy2(jar_backup, jar_path)
            restored += 1

        prefix = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(mc_dir)) + "_"
        if os.path.exists(self.backups_dir):
            for fname in os.listdir(self.backups_dir):
                if fname.startswith(prefix) and fname.endswith(".png"):
                    rel_part = fname[len(prefix) :].replace("_", "/")
                    target_file = os.path.join(mc_dir, rel_part.replace("/", os.sep))
                    if os.path.exists(os.path.dirname(target_file)):
                        shutil.copy2(os.path.join(self.backups_dir, fname), target_file)
                        restored += 1
        return f"تمت استعادة {restored} نسخة احتياطية."

    def _append_log(self, message: str, level: str = "info"):
        msg = safe_str(message).rstrip()
        if not msg:
            return
        low = msg.lower()
        tag = level
        if level == "info":
            if any(k in low for k in ("خطأ", "فشل", "error", "traceback", "exception", "404")):
                tag = "error"
            elif any(k in low for k in ("تحذير", "warn", "غير متوفر", "غير مدعوم")):
                tag = "warn"
            elif any(k in low for k in ("نجاح", "اكتمل", "تم ", "جاهز")):
                tag = "success"

        def _write():
            if not hasattr(self, "log_text"):
                return
            self.log_text.configure(state="normal")
            prefix = {
                "info": "[INFO] ",
                "success": "[OK]   ",
                "warn": "[WARN] ",
                "error": "[ERR]  ",
                "game": "[GAME] ",
            }.get(tag, "[INFO] ")
            self.log_text.insert("end", prefix + msg + "\n", tag)
            self.log_text.see("end")
            self.log_text.configure(state="disabled")

        self.after(0, _write)

    def _clear_log(self):
        if hasattr(self, "log_text"):
            self.log_text.configure(state="normal")
            self.log_text.delete("1.0", "end")
            self.log_text.configure(state="disabled")

    def _copy_log(self):
        if hasattr(self, "log_text"):
            content = self.log_text.get("1.0", "end").strip()
            self.clipboard_clear()
            self.clipboard_append(content)
            self._set_status("تم نسخ سجل اللوق إلى الحافظة.", None)

    def _on_language_selected(self, display_val: str):
        code = "ar"
        for k, v in LANG_DISPLAY_NAMES.items():
            if v == display_val:
                code = k
                break
        self.lang = code
        self._save_config()
        self._apply_language_texts()
        self._append_log(f"تم تغيير لغة الواجهة إلى {display_val}.", "success")

    def _apply_language_texts(self):
        self.title(self._tr("title"))
        if hasattr(self, "lbl_username"):
            self.lbl_username.configure(text=self._tr("username"))
        if hasattr(self, "lbl_top_instance"):
            self.lbl_top_instance.configure(text=self._tr("instance"))
        if hasattr(self, "launch_btn"):
            self.launch_btn.configure(text=self._tr("play"))
        if hasattr(self, "install_loader_btn"):
            self.install_loader_btn.configure(text=self._tr("install_loader"))
        if hasattr(self, "log_title_lbl"):
            self.log_title_lbl.configure(text=self._tr("log_title"))
        if hasattr(self, "clear_log_btn"):
            self.clear_log_btn.configure(text=self._tr("clear_log"))
        if hasattr(self, "copy_log_btn"):
            self.copy_log_btn.configure(text=self._tr("copy_log"))
        if hasattr(self, "save_settings_btn"):
            self.save_settings_btn.configure(text=self._tr("save_settings"))
        if hasattr(self, "lang_label"):
            self.lang_label.configure(text=self._tr("language_label"))

        for c_type, wdict in getattr(self, "_content_widgets", {}).items():
            c_meta = CONTENT_TYPES[c_type]
            if wdict.get("search_btn"):
                wdict["search_btn"].configure(text=self._tr("search"))
            if wdict.get("popular_btn"):
                wdict["popular_btn"].configure(
                    text=f"{self._tr('popular_prefix')} ({self._tr(c_meta['label_key'])})"
                )
            if wdict.get("suggest_label"):
                wdict["suggest_label"].configure(text=self._tr("suggestions"))
            if wdict.get("query_entry"):
                wdict["query_entry"].configure(placeholder_text=self._tr(c_meta["ph_key"]))
            for dl_btn in wdict.get("download_btns", []):
                try:
                    dl_btn.configure(text=self._tr("download"))
                except Exception:
                    pass

    def _build_ui(self):
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=16, pady=(12, 6))

        self.lbl_username = ctk.CTkLabel(
            top, text=self._tr("username"), font=ctk.CTkFont(size=13, weight="bold")
        )
        self.lbl_username.pack(side="left", padx=(12, 6), pady=10)
        self.username_entry = ctk.CTkEntry(top, width=155)
        self.username_entry.insert(0, clean_username(self.config.get("username", "Player_Dev")))
        self.username_entry.pack(side="left", padx=(0, 12), pady=10)

        self.lbl_top_instance = ctk.CTkLabel(
            top, text=self._tr("instance"), font=ctk.CTkFont(size=13, weight="bold")
        )
        self.lbl_top_instance.pack(side="left", padx=(4, 6), pady=10)
        self.top_instance_menu = ctk.CTkOptionMenu(
            top,
            values=list(self.instances.keys()) or ["Default_1.21.4"],
            width=185,
            command=self._on_top_instance_change,
        )
        self.top_instance_menu.pack(side="left", padx=(0, 10), pady=10)

        self.launch_btn = ctk.CTkButton(
            top,
            text=self._tr("play"),
            font=ctk.CTkFont(size=14, weight="bold"),
            height=38,
            width=165,
            command=self._on_play_clicked,
        )
        self.launch_btn.pack(side="right", padx=(6, 12), pady=10)

        self.install_loader_btn = ctk.CTkButton(
            top,
            text=self._tr("install_loader"),
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2E6F40",
            hover_color="#3B8C52",
            height=38,
            width=145,
            command=self._on_install_loader_only_clicked,
        )
        self.install_loader_btn.pack(side="right", padx=6, pady=10)

        self.tabs = ctk.CTkTabview(self, height=390, command=self._on_tab_changed)
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(0, 6))

        self.tab_instances = self.tabs.add(self._tr("tab_instances"))
        self.tab_switcher = self.tabs.add(self._tr("tab_switcher"))
        self.tab_skins = self.tabs.add(self._tr("tab_skins"))
        self.tab_mods = self.tabs.add(self._tr("tab_mods"))
        self.tab_respacks = self.tabs.add(self._tr("tab_respacks"))
        self.tab_shaders = self.tabs.add(self._tr("tab_shaders"))
        self.tab_settings = self.tabs.add(self._tr("tab_settings"))

        self._build_instances_tab()
        self._build_switcher_tab()
        self._build_skins_tab()

        self._content_widgets: dict[str, dict] = {}
        self._content_widgets["mod"] = self._build_content_browser_tab(self.tab_mods, "mod")
        self._content_widgets["resourcepack"] = self._build_content_browser_tab(
            self.tab_respacks, "resourcepack"
        )
        self._content_widgets["shader"] = self._build_content_browser_tab(
            self.tab_shaders, "shader"
        )

        self._build_settings_tab()

        status_box = ctk.CTkFrame(self)
        status_box.pack(fill="x", padx=16, pady=(0, 6))

        self.status_lbl = ctk.CTkLabel(status_box, text=self._tr("ready"), font=ctk.CTkFont(size=12))
        self.status_lbl.pack(anchor="w", padx=12, pady=(6, 2))

        self.progress_bar = ctk.CTkProgressBar(status_box)
        self.progress_bar.set(0)
        self.progress_bar.pack(fill="x", padx=12, pady=(0, 8))

        log_frame = ctk.CTkFrame(self)
        log_frame.pack(fill="both", expand=False, padx=16, pady=(0, 12))

        log_header = ctk.CTkFrame(log_frame, fg_color="transparent")
        log_header.pack(fill="x", padx=10, pady=(6, 2))

        self.log_title_lbl = ctk.CTkLabel(
            log_header,
            text=self._tr("log_title"),
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.log_title_lbl.pack(side="left")

        self.clear_log_btn = ctk.CTkButton(
            log_header,
            text=self._tr("clear_log"),
            width=85,
            height=26,
            fg_color="#6E242E",
            hover_color="#8C2F3C",
            command=self._clear_log,
        )
        self.clear_log_btn.pack(side="right", padx=(4, 0))

        self.copy_log_btn = ctk.CTkButton(
            log_header,
            text=self._tr("copy_log"),
            width=85,
            height=26,
            fg_color="#3A3F4B",
            hover_color="#4E5566",
            command=self._copy_log,
        )
        self.copy_log_btn.pack(side="right", padx=4)

        self.log_text = tk.Text(
            log_frame,
            height=8,
            bg="#12151C",
            fg="#E6EDF3",
            insertbackground="#E6EDF3",
            font=("Consolas", 10),
            relief="flat",
            wrap="word",
            state="disabled",
        )
        self.log_text.pack(fill="x", padx=10, pady=(2, 8))

        self.log_text.tag_configure("info", foreground="#93C5FD")
        self.log_text.tag_configure("success", foreground="#4ADE80")
        self.log_text.tag_configure("warn", foreground="#FACC15")
        self.log_text.tag_configure("error", foreground="#F87171")
        self.log_text.tag_configure("game", foreground="#E2E8F0")

    def _on_tab_changed(self):
        cur_tab = self.tabs.get()
        tab_to_type = {
            self._tr("tab_mods"): "mod",
            self._tr("tab_respacks"): "resourcepack",
            self._tr("tab_shaders"): "shader",
        }
        c_type = tab_to_type.get(cur_tab)
        if c_type and c_type not in self._popular_loaded_types:
            self._popular_loaded_types.add(c_type)
            threading.Thread(
                target=self._search_content, args=(c_type, True), daemon=True
            ).start()

    def _build_content_browser_tab(self, parent_tab, content_type: str) -> dict:
        c_meta = CONTENT_TYPES[content_type]
        container = ctk.CTkFrame(parent_tab, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=4, pady=4)

        bar = ctk.CTkFrame(container)
        bar.pack(fill="x", padx=4, pady=(4, 2))

        provider_menu = ctk.CTkOptionMenu(
            bar, values=["Modrinth", "CurseForge"], width=130
        )
        provider_menu.set("Modrinth")
        provider_menu.pack(side="left", padx=(8, 6), pady=8)

        query_entry = ctk.CTkEntry(bar, placeholder_text=self._tr(c_meta["ph_key"]))
        query_entry.pack(side="left", fill="x", expand=True, padx=6, pady=8)

        popular_btn = ctk.CTkButton(
            bar,
            text=f"{self._tr('popular_prefix')} ({self._tr(c_meta['label_key'])})",
            width=135,
            fg_color="#2E5A44",
            hover_color="#3B7357",
            command=lambda ct=content_type: threading.Thread(
                target=self._search_content, args=(ct, True), daemon=True
            ).start(),
        )
        popular_btn.pack(side="right", padx=4, pady=8)

        search_btn = ctk.CTkButton(
            bar,
            text=self._tr("search"),
            width=95,
            command=lambda ct=content_type: threading.Thread(
                target=self._search_content, args=(ct, False), daemon=True
            ).start(),
        )
        search_btn.pack(side="right", padx=(4, 8), pady=8)

        suggest_frame = ctk.CTkFrame(container, fg_color="#1A1F2B", height=34)
        suggest_frame.pack(fill="x", padx=4, pady=(0, 4))
        suggest_label = ctk.CTkLabel(
            suggest_frame,
            text=self._tr("suggestions"),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#93C5FD",
        )
        suggest_label.pack(side="left", padx=(10, 6), pady=4)
        suggest_buttons_box = ctk.CTkFrame(suggest_frame, fg_color="transparent")
        suggest_buttons_box.pack(side="left", fill="x", expand=True, pady=2)

        query_entry.bind(
            "<KeyRelease>",
            lambda _ev, ct=content_type, qe=query_entry, pm=provider_menu: self._schedule_suggestions(
                ct, qe, pm
            ),
        )
        query_entry.bind(
            "<Return>",
            lambda _ev, ct=content_type: threading.Thread(
                target=self._search_content, args=(ct, False), daemon=True
            ).start(),
        )

        results_box = ctk.CTkScrollableFrame(container)
        results_box.pack(fill="both", expand=True, padx=4, pady=(0, 4))

        ctk.CTkLabel(
            results_box,
            text=f"{self._tr('popular_prefix')} {self._tr(c_meta['label_key'])}...",
            text_color="#B0B8C4",
        ).pack(pady=24)

        return {
            "provider_menu": provider_menu,
            "query_entry": query_entry,
            "suggest_label": suggest_label,
            "suggest_box": suggest_buttons_box,
            "popular_btn": popular_btn,
            "search_btn": search_btn,
            "results_box": results_box,
            "download_btns": [],
        }

    def _schedule_suggestions(self, content_type: str, query_entry, provider_menu):
        if self._suggest_after_id is not None:
            try:
                self.after_cancel(self._suggest_after_id)
            except Exception:
                pass
        txt = safe_str(query_entry.get()).strip()
        if not txt:
            self._render_suggestions(content_type, [], query_entry)
            return
        self._suggest_after_id = self.after(
            260,
            lambda: threading.Thread(
                target=self._fetch_suggestions,
                args=(content_type, txt, safe_str(provider_menu.get(), "Modrinth"), query_entry),
                daemon=True,
            ).start(),
        )

    def _fetch_suggestions(self, content_type: str, prefix: str, provider: str, query_entry):
        c_meta = CONTENT_TYPES[content_type]
        names: list[str] = []
        try:
            if provider == "Modrinth":
                facet_str = f'[["project_type:{c_meta["modrinth_facet"]}"]]'
                r = requests.get(
                    f"{MODRINTH_API_BASE}/search",
                    params={"query": prefix, "limit": 6, "facets": facet_str},
                    timeout=10,
                )
                if r.status_code == 200:
                    for h in (r.json().get("hits") or [])[:6]:
                        if isinstance(h, dict):
                            t = safe_str(h.get("title")).strip()
                            if t and t not in names:
                                names.append(t)
            else:
                key = safe_str(self.config.get("curseforge_api_key")).strip()
                if key:
                    r = requests.get(
                        f"{CURSEFORGE_API_BASE}/mods/search",
                        params={
                            "gameId": 432,
                            "classId": c_meta["cf_class_id"],
                            "searchFilter": prefix,
                            "pageSize": 6,
                        },
                        headers={"x-api-key": key},
                        timeout=10,
                    )
                    if r.status_code == 200:
                        for m in (r.json().get("data") or [])[:6]:
                            if isinstance(m, dict):
                                n = safe_str(m.get("name")).strip()
                                if n and n not in names:
                                    names.append(n)
        except Exception:
            pass
        self.after(0, lambda: self._render_suggestions(content_type, names, query_entry))

    def _render_suggestions(self, content_type: str, names: list[str], query_entry):
        widgets = self._content_widgets.get(content_type)
        if not widgets:
            return
        box = widgets["suggest_box"]
        for w in box.winfo_children():
            w.destroy()
        for title in names[:5]:
            btn = ctk.CTkButton(
                box,
                text=title,
                height=24,
                fg_color="#253349",
                hover_color="#324766",
                font=ctk.CTkFont(size=11),
                command=lambda t=title, ct=content_type, qe=query_entry: self._apply_suggestion(
                    ct, t, qe
                ),
            )
            btn.pack(side="left", padx=3, pady=2)

    def _apply_suggestion(self, content_type: str, title: str, query_entry):
        query_entry.delete(0, "end")
        query_entry.insert(0, title)
        threading.Thread(
            target=self._search_content, args=(content_type, False), daemon=True
        ).start()

    def _get_item_icon(self, icon_url: str):
        if not HAS_PIL or Image is None or ImageTk is None:
            return None
        url = safe_str(icon_url).strip()
        if not url:
            return None
        if url in self._photo_cache:
            return self._photo_cache[url]

        key_hash = re.sub(r"[^A-Za-z0-9]", "_", url)[-48:] or "icon"
        cache_file = os.path.join(self.icons_cache_dir, f"{key_hash}.png")
        try:
            if os.path.exists(cache_file):
                with open(cache_file, "rb") as f:
                    raw_bytes = f.read()
            else:
                resp = requests.get(url, timeout=10)
                resp.raise_for_status()
                raw_bytes = resp.content
                with open(cache_file, "wb") as f:
                    f.write(raw_bytes)

            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA").resize(
                (44, 44), Image.Resampling.LANCZOS
            )
            photo = ImageTk.PhotoImage(img)
            self._photo_cache[url] = photo
            return photo
        except Exception:
            return None

    def _search_content(self, content_type: str, popular_only: bool = False):
        widgets = self._content_widgets.get(content_type)
        if not widgets:
            return
        c_meta = CONTENT_TYPES[content_type]
        label_txt = self._tr(c_meta["label_key"])
        provider = safe_str(widgets["provider_menu"].get(), "Modrinth")
        query = "" if popular_only else safe_str(widgets["query_entry"].get()).strip()

        label_mode = f"{self._tr('popular_prefix')} {label_txt}" if popular_only else f"'{query}' ({label_txt})"
        self._set_status(f"جاري تحميل {label_mode} من {provider}...", None)
        self._append_log(f"جلب قائمة {label_mode} عبر {provider}...", "info")

        results: list[dict] = []
        try:
            if provider == "Modrinth":
                params = {
                    "limit": 16,
                    "index": "downloads" if popular_only or not query else "relevance",
                    "facets": f'[["project_type:{c_meta["modrinth_facet"]}"]]',
                }
                if query:
                    params["query"] = query
                r = requests.get(f"{MODRINTH_API_BASE}/search", params=params, timeout=15)
                r.raise_for_status()
                for h in (r.json().get("hits") or []):
                    if isinstance(h, dict):
                        results.append(
                            {
                                "id": safe_str(h.get("project_id")),
                                "title": safe_str(h.get("title")),
                                "desc": safe_str(h.get("description")),
                                "icon_url": safe_str(h.get("icon_url")),
                                "provider": "Modrinth",
                                "content_type": content_type,
                            }
                        )
            else:
                key = safe_str(self.config.get("curseforge_api_key")).strip()
                if not key:
                    msg = "أدخل CurseForge API Key في تبويب الإعدادات أولاً."
                    self._set_status(msg, None)
                    self._append_log(msg, "warn")
                    return
                params = {
                    "gameId": 432,
                    "classId": c_meta["cf_class_id"],
                    "pageSize": 16,
                    "sortField": 2 if popular_only or not query else 1,
                    "sortOrder": "desc",
                }
                if query:
                    params["searchFilter"] = query
                r = requests.get(
                    f"{CURSEFORGE_API_BASE}/mods/search",
                    params=params,
                    headers={"x-api-key": key, "Accept": "application/json"},
                    timeout=15,
                )
                r.raise_for_status()
                for m in (r.json().get("data") or []):
                    if isinstance(m, dict):
                        logo = m.get("logo") or {}
                        results.append(
                            {
                                "id": safe_str(m.get("id")),
                                "title": safe_str(m.get("name")),
                                "desc": safe_str(m.get("summary")),
                                "icon_url": safe_str(logo.get("thumbnailUrl") or logo.get("url")),
                                "provider": "CurseForge",
                                "content_type": content_type,
                            }
                        )

            for item in results:
                if item.get("icon_url"):
                    self._get_item_icon(item["icon_url"])

            self.after(0, lambda ct=content_type, res=results: self._render_content_results(ct, res))
            self._set_status(f"تم عرض {len(results)} عنصر من {label_txt}.", None)
            self._append_log(f"تم تحميل {len(results)} عنصر بنجاح ({label_mode}).", "success")
        except Exception as exc:
            self._set_status(f"خطأ أثناء التحميل: {exc}", None)
            self._append_log(f"فشل جلب {label_mode}: {exc}", "error")

    def _render_content_results(self, content_type: str, results: list[dict]):
        widgets = self._content_widgets.get(content_type)
        if not widgets:
            return
        box = widgets["results_box"]
        for w in box.winfo_children():
            w.destroy()
        widgets["download_btns"] = []

        if not results:
            ctk.CTkLabel(box, text="لا توجد نتائج.").pack(pady=20)
            return

        for item in results:
            row = ctk.CTkFrame(box)
            row.pack(fill="x", padx=4, pady=4)

            icon_img = self._photo_cache.get(item.get("icon_url", ""))
            if icon_img is not None:
                lbl_img = tk.Label(row, image=icon_img, bg="#212325", bd=0)
                lbl_img.image = icon_img
                lbl_img.pack(side="left", padx=(10, 4), pady=8)
            else:
                placeholder_icon = ctk.CTkLabel(
                    row,
                    text="■",
                    width=44,
                    height=44,
                    fg_color="#2B303A",
                    corner_radius=8,
                )
                placeholder_icon.pack(side="left", padx=(10, 4), pady=8)

            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=8, pady=6)

            ctk.CTkLabel(
                info,
                text=f"{item['title']} [{item['provider']}]",
                font=ctk.CTkFont(size=13, weight="bold"),
                anchor="w",
            ).pack(fill="x")
            ctk.CTkLabel(
                info,
                text=item["desc"][:115],
                text_color="#B0B8C4",
                font=ctk.CTkFont(size=11),
                anchor="w",
            ).pack(fill="x")

            dl_btn = ctk.CTkButton(
                row,
                text=self._tr("download"),
                width=120,
                command=lambda it=item: threading.Thread(
                    target=self._download_content_item, args=(it,), daemon=True
                ).start(),
            )
            dl_btn.pack(side="right", padx=10, pady=8)
            widgets["download_btns"].append(dl_btn)

    def _pick_best_curseforge_file(self, files: list[dict], mc_ver: str, loader: str) -> dict | None:
        if not files:
            return None
        cf_loader_id = LOADER_TO_CF_TYPE.get(loader.lower())

        def score_file(fobj: dict) -> int:
            gvers = [safe_str(x).strip() for x in (fobj.get("gameVersions") or [])]
            has_ver = mc_ver in gvers
            has_loader = True
            if cf_loader_id is not None:
                has_loader = any(
                    safe_str(x).strip().lower() == loader.lower() for x in gvers
                ) or any(
                    isinstance(sgv, dict) and sgv.get("gameVersionTypeId") == cf_loader_id
                    for sgv in (fobj.get("sortableGameVersions") or [])
                )
            has_url = bool(safe_str(fobj.get("downloadUrl")).strip())
            s = 0
            if has_ver:
                s += 10
            if has_loader:
                s += 5
            if has_url:
                s += 3
            return s

        ranked = sorted([f for f in files if isinstance(f, dict)], key=score_file, reverse=True)
        return ranked[0] if ranked else None

    def _download_content_item(self, item: dict):
        c_type = safe_str(item.get("content_type"), "mod")
        c_meta = CONTENT_TYPES.get(c_type, CONTENT_TYPES["mod"])
        label_txt = self._tr(c_meta["label_key"])
        inst_name = self._selected_instance_name()
        meta = self.instances.get(inst_name) or {"version": "1.21.4", "loader": "Fabric"}
        mc_ver = safe_str(meta.get("version"), "1.21.4")
        loader = safe_str(meta.get("loader"), "Fabric").lower()

        target_dir = os.path.join(self._get_mc_dir(inst_name), c_meta["folder"])
        os.makedirs(target_dir, exist_ok=True)

        self._set_status(f"جاري البحث عن ملف {item['title']}...", 0.2)
        self._append_log(
            f"بدء تحميل {label_txt}: {item['title']} [{item['provider']}] للنسخة {inst_name}...",
            "info",
        )
        try:
            if item["provider"] == "Modrinth":
                r = requests.get(f"{MODRINTH_API_BASE}/project/{item['id']}/version", timeout=15)
                r.raise_for_status()
                versions = r.json() or []
                selected_file = None
                for v in versions:
                    if not isinstance(v, dict):
                        continue
                    g_vers = [safe_str(x) for x in (v.get("game_versions") or [])]
                    loaders = [safe_str(x).lower() for x in (v.get("loaders") or [])]
                    if c_type != "mod":
                        if mc_ver in g_vers:
                            files = v.get("files") or []
                            if files and isinstance(files[0], dict):
                                selected_file = files[0]
                                break
                    else:
                        if mc_ver in g_vers and (loader == "vanilla" or loader in loaders):
                            files = v.get("files") or []
                            if files and isinstance(files[0], dict):
                                selected_file = files[0]
                                break
                if not selected_file and versions and isinstance(versions[0], dict):
                    files = versions[0].get("files") or []
                    if files and isinstance(files[0], dict):
                        selected_file = files[0]
                if not selected_file:
                    self._set_status("لم يُعثر على ملف متوافق.", 0)
                    self._append_log(f"لم يُعثر على ملف متوافق لـ {item['title']}.", "warn")
                    return
                dl_url = safe_str(selected_file.get("url")).strip()
                filename = safe_str(selected_file.get("filename")).strip() or f"{item['title']}.zip"
            else:
                key = safe_str(self.config.get("curseforge_api_key")).strip()
                if not key:
                    self._set_status("أدخل CurseForge API Key في تبويب الإعدادات.", 0)
                    self._append_log("CurseForge API Key مفقود.", "warn")
                    return
                headers = {"x-api-key": key, "Accept": "application/json"}
                params = {"pageSize": 25}
                if c_type == "mod" and loader in LOADER_TO_CF_TYPE:
                    params["modLoaderType"] = LOADER_TO_CF_TYPE[loader]

                r = requests.get(
                    f"{CURSEFORGE_API_BASE}/mods/{item['id']}/files",
                    params=params,
                    headers=headers,
                    timeout=15,
                )
                r.raise_for_status()
                files = r.json().get("data") or []
                if not files:
                    r_fb = requests.get(
                        f"{CURSEFORGE_API_BASE}/mods/{item['id']}/files",
                        headers=headers,
                        timeout=15,
                    )
                    r_fb.raise_for_status()
                    files = r_fb.json().get("data") or []

                chosen = self._pick_best_curseforge_file(files, mc_ver, loader)
                if not chosen:
                    self._set_status("لا توجد ملفات متاحة على CurseForge.", 0)
                    self._append_log(f"لا توجد ملفات لـ {item['title']} على CurseForge.", "warn")
                    return

                file_id = safe_str(chosen.get("id")).strip()
                filename = safe_str(chosen.get("fileName")).strip() or f"{item['title']}.zip"
                dl_url = safe_str(chosen.get("downloadUrl")).strip()

                if not dl_url and file_id:
                    dl_resp = requests.get(
                        f"{CURSEFORGE_API_BASE}/mods/{item['id']}/files/{file_id}/download-url",
                        headers=headers,
                        timeout=15,
                    )
                    if dl_resp.status_code == 200:
                        dl_url = safe_str((dl_resp.json() or {}).get("data")).strip()

                if not dl_url:
                    self._set_status("الملف محظور من التحميل المباشر عبر API من صانع المود.", 0)
                    self._append_log(
                        f"الملف '{filename}' لـ {item['title']} لا يوفر رابط تحميل مباشر عبر CurseForge API.",
                        "warn",
                    )
                    return

            self._set_status(f"جاري تنزيل {filename}...", 0.65)
            blob = requests.get(dl_url, timeout=30)
            blob.raise_for_status()
            out_path = os.path.join(target_dir, filename)
            with open(out_path, "wb") as f:
                f.write(blob.content)
            self._set_status(f"تم حفظ {filename} في {c_meta['folder']}/.", 1.0)
            self._append_log(
                f"تم حفظ {filename} داخل {inst_name}/minecraft/{c_meta['folder']}/", "success"
            )
        except Exception as exc:
            self._set_status(f"فشل التحميل: {exc}", 0)
            self._append_log(f"فشل تحميل {item['title']}: {exc}", "error")

    def _build_instances_tab(self):
        left = ctk.CTkFrame(self.tab_instances, width=250)
        left.pack(side="left", fill="y", padx=(8, 6), pady=8)

        ctk.CTkLabel(left, text="النسخ المعزولة", font=ctk.CTkFont(size=15, weight="bold")).pack(
            pady=(12, 8)
        )
        self.inst_list_frame = ctk.CTkScrollableFrame(left, width=225, height=240)
        self.inst_list_frame.pack(padx=10, pady=(0, 8), fill="both", expand=True)

        ctk.CTkButton(
            left,
            text="حذف النسخة",
            fg_color="#8B2635",
            hover_color="#A83244",
            command=self._delete_instance,
        ).pack(padx=10, pady=(0, 12), fill="x")

        right = ctk.CTkFrame(self.tab_instances)
        right.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)

        ctk.CTkLabel(
            right, text="إعداد أو إنشاء نسخة", font=ctk.CTkFont(size=15, weight="bold")
        ).pack(pady=(10, 6))

        form = ctk.CTkFrame(right, fg_color="transparent")
        form.pack(padx=18, pady=2, fill="x")

        ctk.CTkLabel(form, text="اسم النسخة:").grid(row=0, column=0, sticky="w", padx=6, pady=5)
        self.inst_name_entry = ctk.CTkEntry(form, width=265)
        self.inst_name_entry.grid(row=0, column=1, sticky="e", padx=6, pady=5)

        ctk.CTkLabel(form, text="نوع الإصدار:").grid(row=1, column=0, sticky="w", padx=6, pady=5)
        self.ver_type_menu = ctk.CTkOptionMenu(
            form,
            values=["release", "snapshot", "old_beta", "old_alpha"],
            width=265,
            command=lambda _: self._filter_versions(),
        )
        self.ver_type_menu.set("release")
        self.ver_type_menu.grid(row=1, column=1, sticky="e", padx=6, pady=5)

        ctk.CTkLabel(form, text="لودر المودات:").grid(row=2, column=0, sticky="w", padx=6, pady=5)
        self.loader_select_menu = ctk.CTkOptionMenu(
            form,
            values=["Vanilla", "Fabric", "Forge", "NeoForge", "Quilt"],
            width=265,
            command=self._on_loader_changed,
        )
        self.loader_select_menu.set("Vanilla")
        self.loader_select_menu.grid(row=2, column=1, sticky="e", padx=6, pady=5)

        ctk.CTkLabel(form, text="إصدار ماينكرافت:").grid(row=3, column=0, sticky="w", padx=6, pady=5)
        self.ver_select_menu = ctk.CTkOptionMenu(form, values=["جاري التحميل..."], width=265)
        self.ver_select_menu.grid(row=3, column=1, sticky="e", padx=6, pady=5)

        ctk.CTkLabel(form, text="الرام (GB):").grid(row=4, column=0, sticky="w", padx=6, pady=5)
        self.ram_lbl = ctk.CTkLabel(form, text=f"{int(self.config.get('ram_gb', 4) or 4)} GB")
        self.ram_lbl.grid(row=4, column=1, sticky="e", padx=6, pady=5)

        self.compatibility_hint_lbl = ctk.CTkLabel(
            right,
            text="عند اختيار Fabric يتم عرض الإصدارات المدعومة فعلياً من خادم Fabric.",
            text_color="#8FB8E8",
            font=ctk.CTkFont(size=11),
        )
        self.compatibility_hint_lbl.pack(pady=(2, 2))

        self.ram_slider = ctk.CTkSlider(
            right,
            from_=2,
            to=16,
            number_of_steps=14,
            command=lambda v: self.ram_lbl.configure(text=f"{int(round(v))} GB"),
        )
        self.ram_slider.set(int(self.config.get("ram_gb", 4) or 4))
        self.ram_slider.pack(padx=24, pady=(2, 8), fill="x")

        btns = ctk.CTkFrame(right, fg_color="transparent")
        btns.pack(pady=4)

        ctk.CTkButton(btns, text="حفظ النسخة", width=140, command=self._save_instance).pack(
            side="left", padx=5
        )
        ctk.CTkButton(
            btns,
            text="تثبيت اللودر الآن",
            fg_color="#2E6F40",
            hover_color="#3B8C52",
            width=150,
            command=self._on_install_loader_only_clicked,
        ).pack(side="left", padx=5)
        ctk.CTkButton(
            btns,
            text="فتح مجلد النسخة",
            fg_color="#3A3F4B",
            hover_color="#4E5566",
            width=140,
            command=self._open_instance_folder,
        ).pack(side="left", padx=5)

    def _on_loader_changed(self, loader_name: str):
        l_clean = safe_str(loader_name).strip().lower()
        if l_clean == "fabric" and not self.fabric_supported_versions:
            threading.Thread(target=self._fetch_fabric_versions_async, daemon=True).start()
        else:
            self._filter_versions()

    def _fetch_fabric_versions_async(self):
        try:
            self._set_status("جاري جلب قائمة الإصدارات المدعومة رسمياً من Fabric...", None)
            supported = fetch_supported_fabric_versions()
            if supported:
                self.fabric_supported_versions = supported
            self.after(0, self._filter_versions)
            self._set_status("تم تحديث قائمة الإصدارات المدعومة من Fabric.", None)
            self._append_log(f"تم جلب {len(supported)} إصدار مدعوم من Fabric.", "success")
        except Exception as exc:
            self._set_status(f"تعذر جلب إصدارات Fabric المدعومة: {exc}", None)
            self._append_log(f"تعذر جلب إصدارات Fabric: {exc}", "warn")

    def _build_switcher_tab(self):
        box = ctk.CTkFrame(self.tab_switcher)
        box.pack(fill="both", expand=True, padx=12, pady=12)

        ctk.CTkLabel(
            box,
            text="محوّل التصرف والأبعاد (Behavior & Dimension Switcher)",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(pady=(16, 12))

        grid = ctk.CTkFrame(box, fg_color="transparent")
        grid.pack(padx=24, pady=8, fill="x")

        ctk.CTkLabel(grid, text="نمط التصرف / اللعب:", font=ctk.CTkFont(size=13)).grid(
            row=0, column=0, sticky="w", padx=8, pady=10
        )
        self.behavior_menu = ctk.CTkOptionMenu(
            grid,
            values=[
                "Normal (Survival)",
                "Creative / Testing",
                "Hardcore / Challenge",
                "Peaceful / Building",
            ],
            width=260,
        )
        self.behavior_menu.set(safe_str(self.config.get("behavior_mode"), "Normal (Survival)"))
        self.behavior_menu.grid(row=0, column=1, sticky="e", padx=8, pady=10)

        ctk.CTkLabel(grid, text="البُعد المستهدف:", font=ctk.CTkFont(size=13)).grid(
            row=1, column=0, sticky="w", padx=8, pady=10
        )
        self.dimension_menu = ctk.CTkOptionMenu(
            grid,
            values=["Overworld", "The Nether", "The End", "Custom"],
            width=260,
        )
        self.dimension_menu.set(safe_str(self.config.get("target_dimension"), "Overworld"))
        self.dimension_menu.grid(row=1, column=1, sticky="e", padx=8, pady=10)

        ctk.CTkButton(
            box,
            text="تطبيق وحفظ إعدادات المحوّل للنسخة",
            width=240,
            command=self._apply_switcher_settings,
        ).pack(pady=14)

    def _apply_switcher_settings(self):
        inst_name = self._selected_instance_name()
        mc_dir = self._get_mc_dir(inst_name)
        b_mode = safe_str(self.behavior_menu.get(), "Normal (Survival)")
        t_dim = safe_str(self.dimension_menu.get(), "Overworld")

        self.config["behavior_mode"] = b_mode
        self.config["target_dimension"] = t_dim
        if inst_name in self.instances:
            self.instances[inst_name]["behavior_mode"] = b_mode
            self.instances[inst_name]["target_dimension"] = t_dim
        self._save_config()

        profile_path = os.path.join(mc_dir, "launcher_behavior_profile.json")
        with open(profile_path, "w", encoding="utf-8") as f:
            json.dump(
                {"instance": inst_name, "behavior_mode": b_mode, "target_dimension": t_dim},
                f,
                ensure_ascii=False,
                indent=2,
            )
        self._set_status(f"تم حفظ إعدادات المحوّل للنسخة {inst_name} ({b_mode} | {t_dim}).", 1.0)
        self._append_log(f"تم تطبيق المحوّل ({b_mode} | {t_dim}) على {inst_name}.", "success")

    def _build_skins_tab(self):
        left = ctk.CTkFrame(self.tab_skins, width=270)
        left.pack(side="left", fill="y", padx=(8, 6), pady=8)

        ctk.CTkLabel(
            left, text="السكنات المدمجة والمحلية", font=ctk.CTkFont(size=15, weight="bold")
        ).pack(pady=(12, 8))
        self.skins_list_box = ctk.CTkScrollableFrame(left, width=245, height=230)
        self.skins_list_box.pack(padx=10, pady=(0, 8), fill="both", expand=True)

        ctk.CTkButton(left, text="إضافة سكن خارجي (.png)", command=self._import_skin_file).pack(
            padx=10, pady=(0, 6), fill="x"
        )
        ctk.CTkButton(
            left,
            text="إعادة توليد السكنات المدمجة",
            fg_color="#2E5A44",
            hover_color="#3B7357",
            command=self._regenerate_built_in_skins,
        ).pack(padx=10, pady=(0, 6), fill="x")
        ctk.CTkButton(
            left,
            text="حذف السكن المحدد",
            fg_color="#8B2635",
            hover_color="#A83244",
            command=self._remove_selected_skin,
        ).pack(padx=10, pady=(0, 12), fill="x")

        right = ctk.CTkFrame(self.tab_skins)
        right.pack(side="right", fill="both", expand=True, padx=(6, 8), pady=8)

        ctk.CTkLabel(
            right,
            text="نظام الحقن المستقل للسكنات (Independent Skin Injector)",
            font=ctk.CTkFont(size=15, weight="bold"),
        ).pack(pady=(12, 6))

        cur_skin = safe_str(self.config.get("selected_skin"))
        self.active_skin_lbl = ctk.CTkLabel(
            right,
            text=f"السكن النشط: {cur_skin if cur_skin else 'بدون سكن'}",
            font=ctk.CTkFont(size=13),
        )
        self.active_skin_lbl.pack(pady=4)

        model_row = ctk.CTkFrame(right, fg_color="transparent")
        model_row.pack(pady=6)

        ctk.CTkLabel(model_row, text="نوع الذراعين:").pack(side="left", padx=8)
        self.skin_model_menu = ctk.CTkOptionMenu(
            model_row,
            values=["wide", "slim"],
            width=160,
            command=self._on_skin_model_change,
        )
        self.skin_model_menu.set(safe_str(self.config.get("skin_model"), "wide"))
        self.skin_model_menu.pack(side="left", padx=8)

        self.auto_inject_var = tk.BooleanVar(value=bool(self.config.get("auto_inject_skin", True)))
        self.auto_inject_chk = ctk.CTkCheckBox(
            right,
            text="حقن السكن تلقائياً عند الضغط على PLAY",
            variable=self.auto_inject_var,
            command=self._on_auto_inject_toggle,
        )
        self.auto_inject_chk.pack(pady=6)

        ctk.CTkButton(
            right,
            text="حقن السكن المستقل الآن في النسخة",
            width=250,
            command=self._manual_inject_skin,
        ).pack(pady=6)

        ctk.CTkButton(
            right,
            text="استعادة النسخة الاحتياطية الأصلية",
            fg_color="#6E242E",
            hover_color="#8C2F3C",
            width=250,
            command=self._manual_restore_backup,
        ).pack(pady=4)

        ctk.CTkButton(
            right,
            text="فتح مجلد السكنات",
            fg_color="#3A3F4B",
            hover_color="#4E5566",
            width=200,
            command=lambda: os.startfile(self.skins_dir),
        ).pack(pady=4)

    def _on_auto_inject_toggle(self):
        self.config["auto_inject_skin"] = bool(self.auto_inject_var.get())
        self._save_config()

    def _manual_inject_skin(self):
        inst_name = self._selected_instance_name()
        meta = self.instances.get(inst_name) or {"version": "1.21.4"}
        mc_ver = safe_str(meta.get("version"), "1.21.4")
        mc_dir = self._get_mc_dir(inst_name)
        ok, info = self._inject_skin_independently(mc_dir, mc_ver)
        self._set_status(info, 1.0 if ok else 0)
        self._append_log(info, "success" if ok else "warn")

    def _manual_restore_backup(self):
        inst_name = self._selected_instance_name()
        meta = self.instances.get(inst_name) or {"version": "1.21.4"}
        mc_ver = safe_str(meta.get("version"), "1.21.4")
        mc_dir = self._get_mc_dir(inst_name)
        info = self._restore_skin_backup(mc_dir, mc_ver)
        self._set_status(info, 1.0)
        self._append_log(info, "info")

    def _regenerate_built_in_skins(self):
        for fname, rgba in BUILT_IN_SKINS.items():
            with open(os.path.join(self.skins_dir, safe_str(fname)), "wb") as f:
                f.write(make_solid_png_skin(rgba))
        self._refresh_skins_ui()
        self._set_status("تمت إعادة توليد السكنات المدمجة بنجاح.", 1.0)
        self._append_log("تمت إعادة توليد السكنات المدمجة.", "success")

    def _build_settings_tab(self):
        box = ctk.CTkFrame(self.tab_settings)
        box.pack(fill="both", expand=True, padx=12, pady=12)

        lang_row = ctk.CTkFrame(box, fg_color="transparent")
        lang_row.pack(anchor="w", padx=16, pady=(10, 8))

        self.lang_label = ctk.CTkLabel(
            lang_row, text=self._tr("language_label"), font=ctk.CTkFont(size=13, weight="bold")
        )
        self.lang_label.pack(side="left", padx=(0, 10))

        self.lang_menu = ctk.CTkOptionMenu(
            lang_row,
            values=list(LANG_DISPLAY_NAMES.values()),
            width=200,
            command=self._on_language_selected,
        )
        self.lang_menu.set(LANG_DISPLAY_NAMES.get(self.lang, LANG_DISPLAY_NAMES["ar"]))
        self.lang_menu.pack(side="left")

        ctk.CTkLabel(
            box, text="Modrinth API Reference:", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=16, pady=(4, 2))
        self.modrinth_ref_entry = ctk.CTkEntry(box, width=520)
        self.modrinth_ref_entry.insert(
            0, safe_str(self.config.get("modrinth_docs_url"), DEFAULT_MODRINTH_DOCS)
        )
        self.modrinth_ref_entry.pack(anchor="w", padx=16, pady=(0, 6))

        ctk.CTkLabel(
            box, text="CurseForge Docs Reference:", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=16, pady=(2, 2))
        self.curseforge_ref_entry = ctk.CTkEntry(box, width=520)
        self.curseforge_ref_entry.insert(
            0, safe_str(self.config.get("curseforge_docs_url"), DEFAULT_CURSEFORGE_DOCS)
        )
        self.curseforge_ref_entry.pack(anchor="w", padx=16, pady=(0, 6))

        ctk.CTkLabel(
            box, text="CurseForge API Key (x-api-key):", font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=16, pady=(2, 2))
        self.cf_api_key_entry = ctk.CTkEntry(
            box, width=520, placeholder_text="ضع مفتاح CurseForge API هنا عند توفره"
        )
        self.cf_api_key_entry.insert(0, safe_str(self.config.get("curseforge_api_key")))
        self.cf_api_key_entry.pack(anchor="w", padx=16, pady=(0, 8))

        self.save_settings_btn = ctk.CTkButton(
            box, text=self._tr("save_settings"), width=165, command=self._save_settings
        )
        self.save_settings_btn.pack(anchor="w", padx=16, pady=4)

    def _list_skin_files(self) -> list:
        if not os.path.exists(self.skins_dir):
            return []
        return sorted(
            [safe_str(f) for f in os.listdir(self.skins_dir) if safe_str(f).lower().endswith(".png")]
        )

    def _refresh_skins_ui(self):
        skins = self._list_skin_files()
        selected = safe_str(self.config.get("selected_skin"))
        if selected not in skins:
            selected = skins[0] if skins else ""
            self.config["selected_skin"] = selected
            self._save_config()

        for w in self.skins_list_box.winfo_children():
            w.destroy()

        if not skins:
            ctk.CTkLabel(self.skins_list_box, text="لا توجد سكنات.").pack(pady=20)
        else:
            for s_name in skins:
                btn = ctk.CTkButton(
                    self.skins_list_box,
                    text=s_name,
                    anchor="w",
                    fg_color="#1F538D" if s_name == selected else "#2B303A",
                    command=lambda n=s_name: self._select_skin(n),
                )
                btn.pack(fill="x", padx=4, pady=3)

        self.active_skin_lbl.configure(
            text=f"السكن النشط: {selected if selected else 'بدون سكن'}"
        )

    def _select_skin(self, skin_name: str):
        self.config["selected_skin"] = safe_str(skin_name)
        self._save_config()
        self._refresh_skins_ui()

    def _on_skin_model_change(self, model_val: str):
        self.config["skin_model"] = safe_str(model_val, "wide")
        self._save_config()

    def _import_skin_file(self):
        file_path = filedialog.askopenfilename(
            title="اختر ملف سكن ماينكرافت",
            filetypes=[("PNG Skin Image", "*.png")],
        )
        if not file_path:
            return
        base_name = re.sub(r"[^A-Za-z0-9_.-]", "_", os.path.basename(safe_str(file_path)))
        if not base_name.lower().endswith(".png"):
            base_name += ".png"
        shutil.copy2(safe_str(file_path), os.path.join(self.skins_dir, base_name))
        self.config["selected_skin"] = base_name
        self._save_config()
        self._refresh_skins_ui()
        self._set_status(f"تمت إضافة السكن {base_name}.", None)
        self._append_log(f"تمت إضافة السكن {base_name}.", "success")

    def _remove_selected_skin(self):
        selected = safe_str(self.config.get("selected_skin"))
        if not selected:
            return
        full_path = os.path.join(self.skins_dir, selected)
        if os.path.exists(full_path):
            os.remove(full_path)
        self.config["selected_skin"] = ""
        self._save_config()
        self._refresh_skins_ui()
        self._set_status(f"تم حذف السكن {selected}.", None)
        self._append_log(f"تم حذف السكن {selected}.", "info")

    def _save_settings(self):
        self.config["modrinth_docs_url"] = (
            safe_str(self.modrinth_ref_entry.get()).strip() or DEFAULT_MODRINTH_DOCS
        )
        self.config["curseforge_docs_url"] = (
            safe_str(self.curseforge_ref_entry.get()).strip() or DEFAULT_CURSEFORGE_DOCS
        )
        self.config["curseforge_api_key"] = safe_str(self.cf_api_key_entry.get()).strip()
        self.config["auto_inject_skin"] = bool(self.auto_inject_var.get()) if hasattr(self, "auto_inject_var") else True
        cleaned = clean_username(self.username_entry.get())
        self.config["username"] = cleaned
        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, cleaned)
        self._save_config()
        self._set_status("تم حفظ الإعدادات.", None)
        self._append_log("تم حفظ إعدادات اللانشر واللغات والمفاتيح.", "success")

    def _refresh_instances_ui(self):
        names = [safe_str(k).strip() for k in self.instances.keys() if safe_str(k).strip()]
        if not names:
            self._init_default_instance()
            names = list(self.instances.keys())

        cur = safe_str(self.config.get("selected_instance")).strip()
        if cur not in names:
            cur = names[0]
            self.config["selected_instance"] = cur

        self.top_instance_menu.configure(values=names)
        self.top_instance_menu.set(cur)

        for w in self.inst_list_frame.winfo_children():
            w.destroy()

        for name in names:
            meta = self.instances.get(name) or {}
            l_id = safe_str(meta.get("installed_launch_id")).strip()
            badge = " [مثبّت]" if l_id else ""
            txt = (
                f"{name}{badge}\n"
                f"{safe_str(meta.get('version'), '1.21.4')} | "
                f"{safe_str(meta.get('loader'), 'Vanilla')} | "
                f"{int(meta.get('ram_gb', 4) or 4)}G"
            )
            btn = ctk.CTkButton(
                self.inst_list_frame,
                text=txt,
                anchor="w",
                fg_color="#1F538D" if name == cur else "#2B303A",
                command=lambda n=name: self._select_instance(n),
            )
            btn.pack(fill="x", padx=4, pady=4)

        if cur in self.instances:
            meta = self.instances[cur] or {}
            self.inst_name_entry.delete(0, "end")
            self.inst_name_entry.insert(0, cur)
            loader_val = safe_str(meta.get("loader"), "Vanilla")
            self.loader_select_menu.set(loader_val)
            ram = int(meta.get("ram_gb", 4) or 4)
            self.ram_slider.set(ram)
            self.ram_lbl.configure(text=f"{ram} GB")
            if hasattr(self, "behavior_menu"):
                self.behavior_menu.set(safe_str(meta.get("behavior_mode"), "Normal (Survival)"))
            if hasattr(self, "dimension_menu"):
                self.dimension_menu.set(safe_str(meta.get("target_dimension"), "Overworld"))
            self._filter_versions(preferred_ver=safe_str(meta.get("version"), "1.21.4"))

    def _select_instance(self, name: str):
        n_clean = safe_str(name).strip()
        if n_clean in self.instances:
            self.config["selected_instance"] = n_clean
            self._save_config()
            self._refresh_instances_ui()

    def _on_top_instance_change(self, name: str):
        self._select_instance(name)

    def _delete_instance(self):
        if len(self.instances) <= 1:
            self._set_status("لا يمكن حذف آخر نسخة متبقية.", None)
            return
        name = self._selected_instance_name()
        if name in self.instances:
            del self.instances[name]
        self.config["selected_instance"] = next(iter(self.instances.keys()))
        self._save_config()
        self._refresh_instances_ui()
        self._set_status(f"تم حذف النسخة {name}.", None)
        self._append_log(f"تم حذف النسخة {name}.", "info")

    def _open_instance_folder(self):
        os.startfile(self._get_mc_dir(self._selected_instance_name()))

    def _save_instance(self):
        raw = safe_str(self.inst_name_entry.get()).strip()
        clean = re.sub(r"[^A-Za-z0-9_.-]", "_", raw) if raw else ""
        if not clean:
            self._set_status("أدخل اسماً صالحاً للنسخة.", None)
            return
        ver = safe_str(self.ver_select_menu.get()).strip()
        if not ver or "جاري" in ver:
            self._set_status("انتظر اكتمال تحميل قائمة الإصدارات.", None)
            return
        loader = safe_str(self.loader_select_menu.get(), "Vanilla").strip()
        ram = int(round(self.ram_slider.get()))

        prev = self.instances.get(clean) or {}
        keep_id = (
            safe_str(prev.get("installed_launch_id")).strip()
            if prev.get("version") == ver and prev.get("loader") == loader
            else ""
        )
        self.instances[clean] = {
            "version": ver,
            "loader": loader,
            "installed_launch_id": keep_id,
            "ram_gb": ram,
            "behavior_mode": safe_str(
                prev.get("behavior_mode"), safe_str(self.config.get("behavior_mode"), "Normal (Survival)")
            ),
            "target_dimension": safe_str(
                prev.get("target_dimension"), safe_str(self.config.get("target_dimension"), "Overworld")
            ),
        }
        self.config["selected_instance"] = clean
        self.config["ram_gb"] = ram
        self._get_mc_dir(clean)
        self._save_config()
        self._refresh_instances_ui()
        self._set_status(f"تم حفظ النسخة {clean} ({ver} - {loader}).", None)
        self._append_log(f"تم حفظ النسخة {clean} ({ver} | {loader} | {ram}G).", "success")

    def _set_status(self, text=None, progress=None):
        if text is not None:
            t_str = safe_str(text)
            self.after(0, lambda t=t_str: self.status_lbl.configure(text=t))
        if progress is not None:
            val = max(0.0, min(1.0, float(progress)))
            self.after(0, lambda p=val: self.progress_bar.set(p))

    def _set_busy(self, busy: bool):
        self.busy = busy
        state = "disabled" if busy else "normal"
        self.after(0, lambda: self.launch_btn.configure(state=state))
        self.after(0, lambda: self.install_loader_btn.configure(state=state))

    def _fetch_versions(self):
        try:
            self._set_status("جاري جلب قائمة الإصدارات من Mojang وFabric...", None)
            self._append_log("جلب قائمة الإصدارات من Mojang وFabric...", "info")
            self.versions_cache = mll.utils.get_version_list() or []
            try:
                supported = fetch_supported_fabric_versions()
                if supported:
                    self.fabric_supported_versions = supported
            except Exception:
                pass
            self.after(0, self._filter_versions)
            self._set_status("تم تحميل قائمة الإصدارات بنجاح.", None)
            self._append_log(f"تم تحميل {len(self.versions_cache)} إصدار من Mojang.", "success")
        except Exception as exc:
            self._set_status(f"تعذر جلب الإصدارات: {exc}", 0)
            self._append_log(f"تعذر جلب الإصدارات: {exc}", "error")

    def _filter_versions(self, preferred_ver: str = ""):
        t_clean = safe_str(self.ver_type_menu.get(), "release").strip()
        loader_clean = safe_str(self.loader_select_menu.get(), "Vanilla").strip().lower()

        ids = [
            safe_str(v.get("id")).strip()
            for v in self.versions_cache
            if isinstance(v, dict)
            and safe_str(v.get("type")).strip() == t_clean
            and safe_str(v.get("id")).strip()
        ]
        if not ids:
            ids = [
                safe_str(v.get("id")).strip()
                for v in self.versions_cache[:20]
                if isinstance(v, dict) and safe_str(v.get("id")).strip()
            ]
        if not ids:
            ids = ["1.21.4"]

        if loader_clean == "fabric" and self.fabric_supported_versions:
            fabric_set = set(self.fabric_supported_versions)
            filtered_fabric = [vid for vid in ids if vid in fabric_set]
            if filtered_fabric:
                ids = filtered_fabric
                self.compatibility_hint_lbl.configure(
                    text=f"يعرض الإصدارات المدعومة فعلياً من Fabric ({t_clean})."
                )
            else:
                ids = [vid for vid in self.fabric_supported_versions if vid in ids] or self.fabric_supported_versions[:25]
                self.compatibility_hint_lbl.configure(
                    text="لا توجد إصدارات مطابقة لهذا النوع في Fabric؛ تم عرض المدعوم من Fabric."
                )
        else:
            self.compatibility_hint_lbl.configure(
                text="اختر Fabric لعرض الإصدارات المدعومة رسمياً منه تلقائياً."
            )

        self.ver_select_menu.configure(values=ids)
        if preferred_ver and preferred_ver in ids:
            self.ver_select_menu.set(preferred_ver)
        elif "1.21.4" in ids:
            self.ver_select_menu.set("1.21.4")
        else:
            self.ver_select_menu.set(ids[0])

    def _install_loader_only_step(self, mc_ver: str, loader: str, mc_dir: str, cb: dict) -> str:
        v_clean = safe_str(mc_ver, "1.21.4").strip()
        l_name = safe_str(loader, "Vanilla").strip().lower()
        d_clean = safe_str(mc_dir).strip()

        if l_name == "vanilla":
            return v_clean
        if l_name == "fabric":
            return install_fabric_loader(v_clean, d_clean, cb)
        if l_name == "quilt":
            return install_quilt_loader(v_clean, d_clean, cb)
        if l_name == "forge":
            return install_forge_loader(v_clean, d_clean, cb)
        if l_name == "neoforge":
            return install_neoforge_loader(v_clean, d_clean, cb)
        return v_clean

    def _on_install_loader_only_clicked(self):
        if self.busy:
            return
        inst_name = self._selected_instance_name()
        meta = dict(self.instances.get(inst_name) or {})
        self._set_busy(True)
        threading.Thread(
            target=self._loader_only_worker, args=(inst_name, meta), daemon=True
        ).start()

    def _loader_only_worker(self, inst_name: str, meta: dict):
        try:
            mc_ver = safe_str(meta.get("version"), "1.21.4").strip() or "1.21.4"
            loader = safe_str(meta.get("loader"), "Vanilla").strip() or "Vanilla"
            mc_dir = safe_str(self._get_mc_dir(inst_name)).strip()

            if loader.lower() == "vanilla":
                self._set_status(f"النسخة {inst_name} مضبوطة على Vanilla ولا تحتاج لودر.", 1.0)
                self._append_log(f"النسخة {inst_name} تستخدم Vanilla بدون لودر.", "info")
                return

            self._append_log(f"بدء تثبيت اللودر {loader} للإصدار {mc_ver} ({inst_name})...", "info")
            total = [1]

            def set_max(m):
                if m and m > 0:
                    total[0] = m

            def set_msg(msg):
                self._set_status(f"[تثبيت اللودر | {inst_name}] {safe_str(msg)}", None)

            def set_prog(val):
                try:
                    self._set_status(None, float(val or 0) / max(1, int(total[0])))
                except Exception:
                    pass

            cb = {"setStatus": set_msg, "setProgress": set_prog, "setMax": set_max}
            launch_id = self._install_loader_only_step(mc_ver, loader, mc_dir, cb)

            if inst_name in self.instances:
                self.instances[inst_name]["installed_launch_id"] = launch_id
                self._save_config()
                self.after(0, self._refresh_instances_ui)

            self._set_status(
                f"اكتمل تثبيت اللودر {loader} بنجاح ({launch_id}). يمكنك الآن الضغط على PLAY.", 1.0
            )
            self._append_log(f"تم تثبيت اللودر {loader} بنجاح ({launch_id}).", "success")
        except Exception as exc:
            self._set_status(f"فشل تثبيت اللودر: {exc}", 0)
            self._append_log(f"فشل تثبيت اللودر {loader}: {exc}", "error")
        finally:
            self._set_busy(False)

    def _on_play_clicked(self):
        if self.busy:
            return
        username = clean_username(self.username_entry.get())
        self.username_entry.delete(0, "end")
        self.username_entry.insert(0, username)
        self.config["username"] = username

        inst_name = self._selected_instance_name()
        meta = dict(self.instances.get(inst_name) or {})
        meta.setdefault("version", "1.21.4")
        meta.setdefault("loader", "Vanilla")
        meta.setdefault("ram_gb", int(self.config.get("ram_gb", 4) or 4))
        self._save_config()

        self._set_busy(True)
        threading.Thread(
            target=self._launch_worker,
            args=(username, inst_name, meta),
            daemon=True,
        ).start()

    def _stream_game_output(self, proc: subprocess.Popen):
        try:
            if proc.stdout:
                for line in iter(proc.stdout.readline, ""):
                    if not line:
                        break
                    self._append_log(line.rstrip(), "game")
        except Exception:
            pass

    def _launch_worker(self, username: str, inst_name: str, meta: dict):
        try:
            mc_ver = safe_str(meta.get("version"), "1.21.4").strip() or "1.21.4"
            loader = safe_str(meta.get("loader"), "Vanilla").strip() or "Vanilla"
            ram = int(meta.get("ram_gb", 4) or 4)
            mc_dir = safe_str(self._get_mc_dir(inst_name)).strip()

            self._append_log(
                f"تجهيز تشغيل النسخة '{inst_name}' ({mc_ver} | {loader} | {ram}G) للاعب {username}...",
                "info",
            )

            total = [1]

            def set_max(m):
                if m and m > 0:
                    total[0] = m

            def set_msg(msg):
                self._set_status(f"[ملفات اللعبة | {inst_name}] {safe_str(msg)}", None)

            def set_prog(val):
                try:
                    self._set_status(None, float(val or 0) / max(1, int(total[0])))
                except Exception:
                    pass

            cb = {"setStatus": set_msg, "setProgress": set_prog, "setMax": set_max}

            mll.install.install_minecraft_version(mc_ver, mc_dir, callback=cb)

            if bool(self.config.get("auto_inject_skin", True)):
                ok, inj_msg = self._inject_skin_independently(mc_dir, mc_ver)
                self._append_log(inj_msg, "success" if ok else "warn")

            saved_launch_id = safe_str(meta.get("installed_launch_id")).strip()
            launch_id = mc_ver
            if loader.lower() != "vanilla":
                version_json_path = (
                    os.path.join(mc_dir, "versions", saved_launch_id, f"{saved_launch_id}.json")
                    if saved_launch_id
                    else ""
                )
                if saved_launch_id and os.path.exists(version_json_path):
                    launch_id = saved_launch_id
                    self._append_log(f"استخدام اللودر المثبت مسبقاً: {launch_id}", "info")
                else:
                    launch_id = self._install_loader_only_step(mc_ver, loader, mc_dir, cb)
                    if inst_name in self.instances:
                        self.instances[inst_name]["installed_launch_id"] = launch_id
                        self._save_config()
                        self.after(0, self._refresh_instances_ui)

            offline_uuid = str(uuid.uuid5(uuid.NAMESPACE_DNS, username))
            opts = {
                "username": username,
                "uuid": offline_uuid,
                "token": "",
                "jvmArguments": [f"-Xmx{ram}G", f"-Xms{max(1, ram // 2)}G"],
            }
            cmd = mll.command.get_minecraft_command(launch_id, mc_dir, opts)
            clean_cmd = [safe_str(part) for part in (cmd or []) if part is not None]
            if not clean_cmd:
                raise RuntimeError("تعذر توليد أمر تشغيل ماينكرافت.")

            self._set_status(f"تم تشغيل {inst_name} ({launch_id}).", 1.0)
            self._append_log(f"بدء عملية اللعبة ({launch_id})...", "success")

            proc = subprocess.Popen(
                clean_cmd,
                cwd=mc_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            threading.Thread(target=self._stream_game_output, args=(proc,), daemon=True).start()
        except Exception as exc:
            tb_last = traceback.format_exc().strip().splitlines()[-1] if traceback.format_exc() else ""
            self._set_status(f"خطأ أثناء التشغيل: {exc} ({tb_last})", 0)
            self._append_log(f"خطأ أثناء التشغيل: {exc} ({tb_last})", "error")
        finally:
            self._set_busy(False)


if __name__ == "__main__":
    app = PrismLauncherClone()
    app.mainloop()
