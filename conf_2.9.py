__version__ = "2.9"

import sys
if sys.version_info < (3, 10, 5):
    print('Please upgrade your Python version to 3.10.4 or higher')
    sys.exit()
import argparse
from dataclasses import dataclass
import traceback
import ipcalc
import glob
import ipaddress
import re

import pandas as pd
import yaml


# выставим ширину вывода pandas-ы
pd.set_option('display.width', 300)
pd.set_option('display.max_columns', 50)


# --- localization ---
LANG = "ru"

MESSAGES = {
    # --- общие ---
    "configurator_desc": {
        "ru": "Конфигуратор конфигов для AF4",
        "en": "AF4 configuration generator"
    },

    # --- DNS / NTP ---
    "dns_setup": {
        "ru": "Настройка DNS",
        "en": "DNS configuration"
    },
    "ntp_setup": {
        "ru": "Настройка NTP",
        "en": "NTP configuration"
    },

    # --- ошибки ---
    "error_fill_fields": {
        "ru": "Заполните все цветные поля или очистите!",
        "en": "Fill all highlighted fields or clear them!"
    },
    "error_no_cluster": {
        "ru": "Ошибка, не определен интерфейс с ролью CLUSTER!",
        "en": "Error: CLUSTER interface is not defined!"
    },
    "error_no_mgmt": {
        "ru": "Ошибка, не определен интерфейс с ролью MGMT/WAN!",
        "en": "Error: MGMT/WAN interface is not defined!"
    },
    "error_bond_params": {
        "ru": "ОШИБКА: Не хватает параметров для бонда ",
        "en": "ERROR: Missing parameters for bond "
    },

    # --- действия ---
    "enter_os": {
        "ru": "зайти в ОС через консоль под login/pass - pt/positive\n# Все команды выполняются с правами root\n#",
        "en": "log in to the OS via console using login/password: pt/positive\n# All commands must be executed with root privileges\n#"
    },

    "start_tmux": {
        "ru": "запускаем tmux",
        "en": "start tmux"
    },

    # --- сеть ---
    "configure_mgmt": {
        "ru": "настраиваем интерфейс управления",
        "en": "configure management interface"
    },
    "connect_ssh": {
        "ru": "подключаемся по SSH к серверу на MGMT интерфейс ",
        "en": "connect via SSH to the server on the MGMT interface "
    },

    # --- cloud-init ---
    "disable_cloud_init": {
        "ru": "отключаем cloud-init",
        "en": "disable cloud-init"
    },
    "disable_cloud_network": {
        "ru": "отключаем автоматическое управление сетевыми интерфейсами в cloud-init",
        "en": "disable automatic network configuration in cloud-init"
    },

    # --- VIP ---
    "set_vip": {
        "ru": "назначаем VIP-ы для manage, monitoring, border",
        "en": "assign VIPs for manage, monitoring, and border"
    },

    # --- hostname / timezone ---
    "set_hostname": {
        "ru": "задаем hostname",
        "en": "set hostname"
    },
    "set_timezone": {
        "ru": "задаем Timezone",
        "en": "set timezone"
    },

    # --- commit ---
    "commit_warning": {
        "ru": "после этой команды возможно прервется сеть, необходимо переподключиться и продолжить установку",
        "en": "after this command, network connectivity may be interrupted; reconnect and continue the installation"
    },

    # --- роли ---
    "configure_roles": {
        "ru": "настройка роли узла(ов)",
        "en": "configure node roles"
    },
    "password_warning": {
        "ru": "Важно! Пароль должен совпадать. Если запустили с неправильным то нужно удалять и добавлять по новой",
        "en": "Important! Passwords must match. If incorrect, nodes must be removed and added again"
    },
    "clickhouse_warning": {
        "ru": "Узлов с ролью clickhouse должно быть четное число!",
        "en": "The number of nodes with the clickhouse role must be even!"
    },

    # --- установка ---
    "install_infra": {
        "ru": "установка инфраструктуры",
        "en": "install infrastructure"
    },
    "install_grafana": {
        "ru": "установка Grafana",
        "en": "install Grafana"
    },
    "install_af": {
        "ru": "установка AF",
        "en": "install AF"
    },

    # --- ntp warning ---
    "ntp_missing": {
        "ru": "NTP НЕ УКАЗАН! (для продуктива рекомендуется указать)",
        "en": "NTP NOT SPECIFIED! (recommended for production)"
    },

    # --- финал ---
    "install_success": {
        "ru": "если установка завершилась без ошибок, то будет failed = 0",
        "en": "if installation completes successfully, failed = 0"
    },
    "ui_login": {
        "ru": "подключаемся в UI под login/password - admin/positive и запрашиваем лицензию",
        "en": "log in to the UI using admin/positive and request a license"
    },
    "grafana_access": {
        "ru": "Grafana доступна по ссылке ниже, login/password - admin/admin",
        "en": "Grafana is available at the link below (admin/admin)"
    },

    # --- bonds ---
    "bond_setup": {
        "ru": "настройка бонда ",
        "en": "configure bond "
    },

    # --- интерфейсы ---
    "configure_interface": {
        "ru": "настройка интерфейса ",
        "en": "configure interface "
    },
    "add_gateway_table": {
        "ru": "добавляем шлюз через отдельную таблицу для ",
        "en": "add gateway via separate routing table for "
    },

    # --- файлы ---
    "file_created": {
        "ru": "создан успешно!",
        "en": "created successfully!"
    },
    "tasks_added": {
        "ru": "Таски добавлены для ноды ",
        "en": "Tasks added for node "
    },
    "checks_added": {
        "ru": "Проверки добавлены для ноды ",
        "en": "Checks added for node "
    },
    "manual_commands_hint": {
        "ru": "Команды для ручной установки можно посмотреть в файлике {file}",
        "en": "Manual installation commands can be found in the file {file}"
    },
    "auto_install_hint": {
        "ru": "Для автоматической установки информация в файлике {file}",
        "en": "For automated installation, see the file {file}"
    },

    # --- misc ---
    "empty_nodes": {
        "ru": "Список узлов af_nodes пуст!",
        "en": "af_nodes list is empty!"
    },
    "invalid_function": {
        "ru": "функция должна возвращать список!",
        "en": "function must return a list!"
    },
    "no_commands": {
        "ru": "Ни одна из функций не вернула команды!",
        "en": "No commands were returned by any function!"
    },

    # --- python version ---
    "python_version": {
        "ru": "Пожалуйста обновите Python до версии 3.10.4 или выше",
        "en": "Please upgrade Python to version 3.10.4 or higher"
    },

    # --- exit ---
    "press_enter": {
        "ru": "Нажмите Enter для выхода...",
        "en": "Press Enter to exit..."
    },
    "error_occurred": {
        "ru": "Произошла ошибка:",
        "en": "An error occurred:"
    },
    "traceback": {
        "ru": "Трассировка ошибки:",
        "en": "Traceback:"
    }
}
    

def t(key, **kwargs):
    text = MESSAGES.get(key, {}).get(LANG, key)
    return text.format(**kwargs)


# ============================================================================
# ПРОВЕРКИ КОНФИГУРАЦИИ / CONFIGURATION VALIDATION
#
# Ниже — только проверки входного Excel-файла. Они выполняются ДО основной
# логики и ничего не генерируют. Основная логика начинается после следующего
# баннера «ОСНОВНАЯ ЛОГИКА / MAIN LOGIC».
# ============================================================================

class ConfigError(Exception):
    """Ошибка чтения или структуры входного файла."""


@dataclass
class AllowedValues:
    node_roles: set
    interface_roles: set
    modes: set
    bond_modes: set
    booleans: set
    timezones: set


def vmsg(ru, en):
    """Локализованная строка для проверок."""
    return ru if LANG == "ru" else en


FORBIDDEN_NETS = [
    ipaddress.ip_network("10.233.0.0/17"),
    ipaddress.ip_network("169.254.0.0/16"),
    ipaddress.ip_network("172.20.1.0/24"),
]

# (name, ip, mask, gw, role, mode) — 0-based row indexes in the DataFrame.
IFACE_ROWS = [
    (3, 4, 5, 6, 7, 8),
    (9, 10, 11, 12, 13, 14),
    (15, 16, 17, 18, 19, 20),
    (21, 22, 23, 24, 25, 26),
]

# (bond_name, int1, int2, mode, tag1..tag4) — 0-based row indexes.
BOND_ROWS = [
    ("bond0", 38, 39, 40, (41, 42, 43, 44)),
    ("bond1", 45, 46, 47, (48, 49, 50, 51)),
    ("bond2", 52, 53, 54, (55, 56, 57, 58)),
    ("bond3", 59, 60, 61, (62, 63, 64, 65)),
]

ROW_NODE_ROLE = 0
ROW_PASSWORD = 1
ROW_HOSTNAME = 2
ROW_DEFAULT_GW = 27
ROW_NTP = 29
ROW_DNS = 31
ROW_VIP_MONITORING = 32
ROW_VIP_MANAGE = 33
ROW_VIP_BORDER = 34
ROW_TIMEZONE = 35
ROW_CLOUD_INIT = 36
ROW_BONDS = 37

BASE_ROLES = {"base", "base-worker"}
VIP_FIELDS = (
    ("VIP monitoring", ROW_VIP_MONITORING),
    ("VIP manage", ROW_VIP_MANAGE),
    ("VIP border", ROW_VIP_BORDER),
)

HOSTNAME_RE = re.compile(r"^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?$")
IFNAME_RE = re.compile(r"^[A-Za-z0-9_.-]{1,15}$")


def _text(value):
    if value is None:
        return ""
    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass
    return str(value).strip()


def _raw(value):
    if value is None:
        return ""
    try:
        if pd.isna(value):
            return ""
    except (TypeError, ValueError):
        pass
    return str(value)


def _node(df, n, row):
    return _text(df.iloc[row]["node%d" % n])


def _param(df, row):
    return _text(df.iloc[row]["param"])


def _col_letter(n):
    """node1 -> C, node30 -> AF."""
    num = 2 + n
    result = ""
    while num:
        num, rem = divmod(num - 1, 26)
        result = chr(65 + rem) + result
    return result


def _cell(n, row):
    return "%s%d" % (_col_letter(n), row + 2)


def _param_cell(row):
    return "B%d" % (row + 2)


def _node_label(df, n):
    hostname = _node(df, n, ROW_HOSTNAME)
    base = vmsg("Нода %d" % n, "Node %d" % n)
    return "%s (%s)" % (base, hostname) if hostname else base


def _ip_address(value):
    try:
        return ipaddress.IPv4Address(value)
    except Exception:
        return None


def _ip_reason(ip):
    if ip.is_unspecified or ip.is_loopback or ip.is_multicast or ip.is_reserved:
        return vmsg("зарезервированный или служебный адрес", "reserved or special address")
    if int(str(ip).split(".")[0]) == 0:
        return vmsg("адрес из сети 0.0.0.0/8", "address from 0.0.0.0/8")
    for net in FORBIDDEN_NETS:
        if ip in net:
            return vmsg("адрес входит в запрещённую подсеть %s" % net,
                        "address is in forbidden subnet %s" % net)
    return None


def _mask_ok(mask):
    try:
        net = ipaddress.IPv4Network("0.0.0.0/%s" % mask)
    except Exception:
        return False
    return net.prefixlen >= 1 and str(net.netmask) == mask


def _network(ip, mask):
    try:
        return ipaddress.IPv4Network("%s/%s" % (ip, mask), strict=False)
    except Exception:
        return None


def _hostname_ok(value):
    if not value or len(value) > 253:
        return False
    return all(HOSTNAME_RE.match(part) for part in value.split("."))


def _ifname_ok(value):
    # Linux ifname: eth0, ens192, bond0, bond1.123, ...
    return value not in (".", "..") and bool(IFNAME_RE.match(value))


def _int_value(value):
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != int(number):
        return None
    return int(number)


def _bad_password_chars(password):
    bad = set()
    for ch in password:
        if ch in "#'\"\\" or ch.isspace():
            bad.add(ch)
    return bad


def read_check_vars(excel_file, sheet="Check_vars"):
    """Читает допустимые значения с листа Check_vars."""
    try:
        cv = pd.read_excel(excel_file, sheet_name=sheet, header=None)
    except Exception as exc:
        raise ConfigError(vmsg(
            "Не удалось прочитать лист %s: %s" % (sheet, exc),
            "Cannot read sheet %s: %s" % (sheet, exc),
        ))

    def values(rows, column):
        result = []
        for row in rows:
            if 0 <= row - 1 < len(cv) and 0 <= column - 1 < cv.shape[1]:
                text = _text(cv.iat[row - 1, column - 1])
                if text:
                    result.append(text)
        return result

    node_roles = set(values(range(2, 5), 1))
    interface_roles = set(values(range(7, 11), 1))
    modes = set(values(range(13, 15), 1))
    bond_modes = set()
    for value in values(range(17, 24), 2):
        number = _int_value(value)
        if number is not None:
            bond_modes.add(number)
    booleans = set(values(range(25, 27), 2))
    timezones = set(values(range(1, 595), 4))

    missing = []
    if not node_roles:
        missing.append("A2:A4 (node roles)")
    if not interface_roles:
        missing.append("A7:A10 (interface roles)")
    if not modes:
        missing.append("A13:A14 (modes)")
    if not bond_modes:
        missing.append("B17:B23 (bond modes)")
    if not booleans:
        missing.append("B25:B26 (yes/no)")
    if not timezones:
        missing.append("D1:D594 (timezones)")
    if missing:
        raise ConfigError(vmsg(
            "В Check_vars не найдены обязательные списки: " + ", ".join(missing),
            "Required lists are missing in Check_vars: " + ", ".join(missing),
        ))

    return AllowedValues(node_roles, interface_roles, modes, bond_modes, booleans, timezones)


def validate_config(df, allowed):
    """Проверяет конфигурацию и возвращает (ошибки, предупреждения)."""
    errors = []
    warnings = []

    if df.shape[0] < 66:
        errors.append(vmsg(
            "Лист содержит только %d строк, нужно минимум 66 (до 67-й строки)" % df.shape[0],
            "Sheet has only %d rows, at least 66 required (up to row 67)" % df.shape[0],
        ))
        return errors, warnings
    if df.shape[1] < 31:
        errors.append(vmsg(
            "Лист содержит только %d колонок, нужно минимум 31" % df.shape[1],
            "Sheet has only %d columns, at least 31 required" % df.shape[1],
        ))
        return errors, warnings

    active = []
    for n in range(1, 31):
        role = _node(df, n, ROW_NODE_ROLE)
        if role:
            active.append(n)
            continue
        filled = [_cell(n, row) for row in range(66) if _raw(df.iloc[row]["node%d" % n]) != ""]
        if filled:
            errors.append("%s: %s" % (
                _node_label(df, n),
                vmsg(
                    "роль не заполнена, но заполнены поля: " + ", ".join(filled[:8]),
                    "role is empty but these fields are filled: " + ", ".join(filled[:8]),
                ),
            ))

    if not active:
        errors.append(vmsg(
            "Нет ни одной активной ноды: не заполнена ни одна роль.",
            "No active nodes: no role is filled.",
        ))
        return errors, warnings

    for n in active:
        for row in range(66):
            raw = _raw(df.iloc[row]["node%d" % n])
            if raw != raw.strip():
                errors.append("%s: %s — %s" % (
                    _node_label(df, n),
                    _cell(n, row),
                    vmsg("значение содержит пробелы в начале/конце",
                         "value has leading/trailing spaces"),
                ))

    timezone_value = _param(df, ROW_TIMEZONE)
    if not timezone_value:
        errors.append("%s: %s — %s" % (
            vmsg("Общие параметры", "Global parameters"),
            _param_cell(ROW_TIMEZONE),
            vmsg("timezone не заполнен", "timezone is empty"),
        ))
    elif timezone_value not in allowed.timezones:
        errors.append("%s: %s — %s" % (
            vmsg("Общие параметры", "Global parameters"),
            _param_cell(ROW_TIMEZONE),
            vmsg("timezone «%s» отсутствует в Check_vars" % timezone_value,
                 "timezone «%s» is not in Check_vars" % timezone_value),
        ))

    for row, label in ((ROW_CLOUD_INIT, "cloud-init"), (ROW_BONDS, "bonds")):
        value = _param(df, row)
        if value not in allowed.booleans:
            errors.append("%s: %s — %s" % (
                vmsg("Общие параметры", "Global parameters"),
                _param_cell(row),
                vmsg("%s должно быть yes или no, сейчас «%s»" % (label, value),
                     "%s must be yes or no, now «%s»" % (label, value)),
            ))

    dns_values = [(n, _node(df, n, ROW_DNS)) for n in (1, 2, 3) if _node(df, n, ROW_DNS)]
    if not dns_values:
        errors.append(vmsg("Общие параметры: не задан ни один DNS",
                           "Global parameters: no DNS is set"))
    for n, value in dns_values:
        if _ip_address(value) is None:
            errors.append("%s: %s — %s" % (
                _node_label(df, n), _cell(n, ROW_DNS),
                vmsg("DNS «%s» не является IPv4" % value,
                     "DNS «%s» is not IPv4" % value),
            ))
    extra_dns = [_cell(n, ROW_DNS) for n in range(4, 31) if _node(df, n, ROW_DNS)]
    if extra_dns:
        errors.append("%s: %s — %s" % (
            vmsg("Общие параметры", "Global parameters"),
            ", ".join(extra_dns),
            vmsg("DNS поддерживается только в node1–node3",
                 "DNS is supported only in node1–node3"),
        ))

    ntp_values = [(n, _node(df, n, ROW_NTP)) for n in (1, 2, 3) if _node(df, n, ROW_NTP)]
    if not ntp_values:
        errors.append(vmsg("Общие параметры: не задан ни один NTP",
                           "Global parameters: no NTP is set"))
    for n, value in ntp_values:
        host = value[:-1] if value.endswith(".") else value
        if _ip_address(value) is None and not _hostname_ok(host.lower()):
            errors.append("%s: %s — %s" % (
                _node_label(df, n), _cell(n, ROW_NTP),
                vmsg("NTP «%s» не является IPv4 или FQDN" % value,
                     "NTP «%s» is not IPv4 or FQDN" % value),
            ))
    extra_ntp = [_cell(n, ROW_NTP) for n in range(4, 31) if _node(df, n, ROW_NTP)]
    if extra_ntp:
        errors.append("%s: %s — %s" % (
            vmsg("Общие параметры", "Global parameters"),
            ", ".join(extra_ntp),
            vmsg("NTP поддерживается только в node1–node3",
                 "NTP is supported only in node1–node3"),
        ))

    extra_vip = [
        _cell(n, row)
        for n in range(2, 31)
        for _, row in VIP_FIELDS
        if _node(df, n, row) and not _node(df, n, row).lower().startswith(("http://", "https://"))
    ]
    if extra_vip:
        errors.append("%s: %s — %s" % (
            vmsg("Общие параметры", "Global parameters"),
            ", ".join(extra_vip),
            vmsg("VIP поддерживаются только в node1", "VIPs are supported only in node1"),
        ))

    all_iface_ips = {}
    all_gateways = {}
    hostnames = {}
    node_ifaces = {}
    base_nodes = []
    bonds_enabled = _param(df, ROW_BONDS) == "yes"

    for n in active:
        label = _node_label(df, n)
        role = _node(df, n, ROW_NODE_ROLE)
        password = _raw(df.iloc[ROW_PASSWORD]["node%d" % n])
        hostname = _node(df, n, ROW_HOSTNAME)

        if role not in allowed.node_roles:
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_NODE_ROLE),
                vmsg(
                    "недопустимая роль узла «%s»; допустимо: %s" % (
                        role, ", ".join(sorted(allowed.node_roles))),
                    "invalid node role «%s»; allowed: %s" % (
                        role, ", ".join(sorted(allowed.node_roles))),
                ),
            ))
        if role in BASE_ROLES:
            base_nodes.append(n)

        if not password:
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_PASSWORD),
                vmsg("пароль не заполнен", "password is empty"),
            ))
        else:
            bad = _bad_password_chars(password)
            if bad:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, ROW_PASSWORD),
                    vmsg(
                        "пароль содержит запрещённые символы: %s" % ", ".join(repr(ch) for ch in sorted(bad)),
                        "password contains forbidden characters: %s" % ", ".join(repr(ch) for ch in sorted(bad)),
                    ),
                ))

        if not hostname:
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_HOSTNAME),
                vmsg("hostname не заполнен", "hostname is empty"),
            ))
        elif not _hostname_ok(hostname):
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_HOSTNAME),
                vmsg("hostname «%s» не соответствует RFC1123" % hostname,
                     "hostname «%s» does not match RFC1123" % hostname),
            ))
        else:
            hostnames.setdefault(hostname, []).append(n)

        ifaces = []
        role_counts = {}
        name_counts = {}
        for r_name, r_ip, r_mask, r_gw, r_role, r_mode in IFACE_ROWS:
            name = _node(df, n, r_name)
            ip = _node(df, n, r_ip)
            mask = _node(df, n, r_mask)
            gw = _node(df, n, r_gw)
            iface_role = _node(df, n, r_role)
            mode = _node(df, n, r_mode)
            values = (name, ip, mask, gw, iface_role, mode)
            if not any(values):
                continue

            missing = []
            if not name:
                missing.append("name")
            if not iface_role:
                missing.append("role")
            if not mode:
                missing.append("mode")
            if missing:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_name),
                    vmsg(
                        "интерфейс заполнен частично, отсутствуют: " + ", ".join(missing),
                        "interface is partially filled, missing: " + ", ".join(missing),
                    ),
                ))

            if name:
                if not _ifname_ok(name):
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_name),
                        vmsg("недопустимое имя интерфейса «%s»" % name,
                             "invalid interface name «%s»" % name),
                    ))
                name_counts[name] = name_counts.get(name, 0) + 1
                if name_counts[name] == 2:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_name),
                        vmsg("имя интерфейса «%s» повторяется" % name,
                             "interface name «%s» is duplicated" % name),
                    ))

            if iface_role:
                if iface_role not in allowed.interface_roles:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_role),
                        vmsg(
                            "недопустимая роль интерфейса «%s»; допустимо: %s" % (
                                iface_role, ", ".join(sorted(allowed.interface_roles))),
                            "invalid interface role «%s»; allowed: %s" % (
                                iface_role, ", ".join(sorted(allowed.interface_roles))),
                        ),
                    ))
                else:
                    role_counts[iface_role] = role_counts.get(iface_role, 0) + 1
                    if role_counts[iface_role] == 2:
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, r_role),
                            vmsg(
                                "роль интерфейса %s указана более одного раза" % iface_role,
                                "interface role %s is specified more than once" % iface_role,
                            ),
                        ))

            if mode and mode not in allowed.modes:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_mode),
                    vmsg(
                        "недопустимый режим «%s»; допустим только %s" % (
                            mode, ", ".join(sorted(allowed.modes))),
                        "invalid mode «%s»; only %s is allowed" % (
                            mode, ", ".join(sorted(allowed.modes))),
                    ),
                ))

            if mode == "static" and not ip:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_ip),
                    vmsg("для static не заполнен IP", "IP is empty for static mode"),
                ))
            if mode == "static" and not mask:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_mask),
                    vmsg("для static не заполнена маска", "netmask is empty for static mode"),
                ))

            ip_obj = None
            net = None
            if ip:
                ip_obj = _ip_address(ip)
                if ip_obj is None:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_ip),
                        vmsg("«%s» не является корректным IPv4" % ip,
                             "«%s» is not a valid IPv4 address" % ip),
                    ))
                else:
                    reason = _ip_reason(ip_obj)
                    if reason:
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, r_ip),
                            vmsg("IP %s: %s" % (ip, reason), "IP %s: %s" % (ip, reason)),
                        ))
            if mask and not _mask_ok(mask):
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_mask),
                    vmsg("«%s» не является непрерывной маской" % mask,
                         "«%s» is not a contiguous netmask" % mask),
                ))
            if ip_obj is not None and mask and _mask_ok(mask):
                net = _network(str(ip_obj), mask)
                if net is not None:
                    for forbidden in FORBIDDEN_NETS:
                        if net.overlaps(forbidden):
                            errors.append("%s: %s — %s" % (
                                label, _cell(n, r_mask),
                                vmsg(
                                    "подсеть %s пересекается с запрещённой подсетью %s" % (
                                        net, forbidden),
                                    "subnet %s overlaps the forbidden subnet %s" % (
                                        net, forbidden),
                                ),
                            ))
                if net is not None and net.prefixlen < 31:
                    if ip_obj in (net.network_address, net.broadcast_address):
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, r_ip),
                            vmsg("IP %s является адресом сети или широковещательным" % ip,
                                 "IP %s is a network or broadcast address" % ip),
                        ))

            gw_obj = None
            if gw:
                gw_obj = _ip_address(gw)
                if gw_obj is None:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_gw),
                        vmsg("«%s» не является корректным IPv4" % gw,
                             "«%s» is not a valid IPv4 address" % gw),
                    ))
                elif net is not None and gw_obj not in net:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_gw),
                        vmsg(
                            "шлюз %s не входит в подсеть %s интерфейса %s" % (
                                gw, net, name or iface_role),
                            "gateway %s is not in subnet %s of interface %s" % (
                                gw, net, name or iface_role),
                        ),
                    ))
            if iface_role == "CLUSTER" and gw:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, r_gw),
                    vmsg("у CLUSTER-интерфейса не должно быть шлюза",
                         "CLUSTER interface must not have a gateway"),
                ))

            if ip_obj is not None:
                all_iface_ips.setdefault(str(ip_obj), []).append((n, _cell(n, r_ip), iface_role))
            if gw_obj is not None:
                all_gateways.setdefault(str(gw_obj), []).append((n, _cell(n, r_gw)))

            ifaces.append({
                "role": iface_role,
                "name": name,
                "ip": str(ip_obj) if ip_obj is not None else "",
                "gw": str(gw_obj) if gw_obj is not None else "",
                "net": net,
                "cell_ip": _cell(n, r_ip),
            })

        node_ifaces[n] = ifaces

        if not any(x["role"] == "CLUSTER" for x in ifaces):
            errors.append("%s: %s — %s" % (
                label, vmsg("интерфейсы", "interfaces"),
                vmsg("не найден интерфейс с ролью CLUSTER",
                     "no interface with role CLUSTER"),
            ))
        if not any(x["role"] in ("MGMT", "WAN") for x in ifaces):
            errors.append("%s: %s — %s" % (
                label, vmsg("интерфейсы", "interfaces"),
                vmsg("не найден интерфейс с ролью MGMT или WAN",
                     "no interface with role MGMT or WAN"),
            ))

        dgw = _node(df, n, ROW_DEFAULT_GW)
        if not dgw:
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_DEFAULT_GW),
                vmsg("default_gw не заполнен", "default_gw is empty"),
            ))
        elif dgw == "CLUSTER":
            errors.append("%s: %s — %s" % (
                label, _cell(n, ROW_DEFAULT_GW),
                vmsg("default_gw не может быть CLUSTER", "default_gw cannot be CLUSTER"),
            ))
        else:
            matches = [x for x in ifaces if x["role"] == dgw]
            if not matches:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, ROW_DEFAULT_GW),
                    vmsg(
                        "default_gw «%s» не совпадает ни с одной ролью интерфейса" % dgw,
                        "default_gw «%s» does not match any interface role" % dgw,
                    ),
                ))
            elif not matches[0]["gw"]:
                errors.append("%s: %s — %s" % (
                    label, _cell(n, ROW_DEFAULT_GW),
                    vmsg(
                        "у интерфейса с ролью %s (default_gw) не заполнен шлюз" % dgw,
                        "interface with role %s (default_gw) has no gateway" % dgw,
                    ),
                ))

        non_cluster = [x for x in ifaces if x["role"] != "CLUSTER" and x["net"] is not None]
        for first in range(len(non_cluster)):
            for second in range(first + 1, len(non_cluster)):
                if non_cluster[first]["net"].overlaps(non_cluster[second]["net"]):
                    errors.append("%s: %s — %s" % (
                        label, non_cluster[first]["cell_ip"],
                        vmsg(
                            "подсеть %s пересекается с подсетью %s (%s)" % (
                                non_cluster[first]["net"], non_cluster[second]["net"],
                                non_cluster[second]["name"]),
                            "subnet %s overlaps subnet %s (%s)" % (
                                non_cluster[first]["net"], non_cluster[second]["net"],
                                non_cluster[second]["name"]),
                        ),
                    ))

    for hostname, nodes in hostnames.items():
        if len(nodes) > 1:
            errors.append(vmsg(
                "hostname «%s» повторяется у нод: %s" % (
                    hostname, ", ".join(str(x) for x in nodes)),
                "hostname «%s» is duplicated on nodes: %s" % (
                    hostname, ", ".join(str(x) for x in nodes)),
            ))

    for ip, owners in all_iface_ips.items():
        if len(owners) > 1:
            errors.append(vmsg(
                "IP %s используется несколько раз: %s" % (
                    ip, ", ".join("%s (нода %s)" % (cell, n) for n, cell, _ in owners)),
                "IP %s is used more than once: %s" % (
                    ip, ", ".join("%s (node %s)" % (cell, n) for n, cell, _ in owners)),
            ))

    cluster_nets = {}
    for n, ifaces in node_ifaces.items():
        for iface in ifaces:
            if iface["role"] == "CLUSTER" and iface["net"] is not None:
                cluster_nets.setdefault(str(iface["net"]), []).append((n, iface["cell_ip"]))
    if len(cluster_nets) > 1:
        errors.append(vmsg(
            "CLUSTER-интерфейсы находятся в разных подсетях: %s" % ", ".join(sorted(cluster_nets)),
            "CLUSTER interfaces are in different subnets: %s" % ", ".join(sorted(cluster_nets)),
        ))

    for cluster_text in cluster_nets:
        cluster_net = ipaddress.IPv4Network(cluster_text)
        for n, ifaces in node_ifaces.items():
            for iface in ifaces:
                if iface["role"] != "CLUSTER" and iface["net"] is not None \
                        and cluster_net.overlaps(iface["net"]):
                    errors.append("%s: %s — %s" % (
                        _node_label(df, n), iface["cell_ip"],
                        vmsg(
                            "подсеть %s пересекается с CLUSTER-подсетью %s" % (
                                iface["net"], cluster_net),
                            "subnet %s overlaps the CLUSTER subnet %s" % (
                                iface["net"], cluster_net),
                        ),
                    ))

    if not base_nodes:
        errors.append(vmsg(
            "Нет ни одной ноды с ролью base/base-worker: VIP не к чему привязать.",
            "No node with role base/base-worker: VIPs cannot be attached.",
        ))

    management_nets = {}
    for n in base_nodes:
        ifaces = node_ifaces.get(n, [])
        mgmt = [x for x in ifaces if x["role"] == "MGMT"]
        if not mgmt:
            mgmt = [x for x in ifaces if x["role"] == "WAN"]
        if mgmt and mgmt[0]["net"] is not None:
            iface = mgmt[0]
            management_nets.setdefault(str(iface["net"]), []).append(
                (n, iface["cell_ip"], iface["ip"]))

    if len(management_nets) > 1:
        errors.append(vmsg(
            "управляющие интерфейсы base-нод находятся в разных подсетях: %s" % (
                ", ".join(sorted(management_nets))),
            "management interfaces of base nodes are in different subnets: %s" % (
                ", ".join(sorted(management_nets))),
        ))

    management_net = None
    single_base_mgmt_ip = None
    if len(management_nets) == 1:
        management_text = next(iter(management_nets))
        management_net = ipaddress.IPv4Network(management_text)
        if len(base_nodes) == 1:
            single_base_mgmt_ip = management_nets[management_text][0][2]

    for vip_name, row in VIP_FIELDS:
        value = _node(df, 1, row)
        cell = _cell(1, row)
        if not value:
            errors.append("%s: %s — %s" % (
                _node_label(df, 1), cell,
                vmsg("%s не заполнен" % vip_name, "%s is empty" % vip_name),
            ))
            continue
        ip_obj = _ip_address(value)
        if ip_obj is None:
            errors.append("%s: %s — %s" % (
                _node_label(df, 1), cell,
                vmsg("%s «%s» не является корректным IPv4" % (vip_name, value),
                     "%s «%s» is not a valid IPv4 address" % (vip_name, value)),
            ))
            continue
        reason = _ip_reason(ip_obj)
        if reason:
            errors.append("%s: %s — %s" % (
                _node_label(df, 1), cell,
                vmsg("%s %s: %s" % (vip_name, value, reason),
                     "%s %s: %s" % (vip_name, value, reason)),
            ))
        for cluster_text in cluster_nets:
            if ip_obj in ipaddress.IPv4Network(cluster_text):
                errors.append("%s: %s — %s" % (
                    _node_label(df, 1), cell,
                    vmsg(
                        "%s %s попадает в CLUSTER-подсеть %s" % (vip_name, value, cluster_text),
                        "%s %s falls into the CLUSTER subnet %s" % (vip_name, value, cluster_text),
                    ),
                ))
        if management_net is not None:
            if ip_obj not in management_net:
                errors.append("%s: %s — %s" % (
                    _node_label(df, 1), cell,
                    vmsg(
                        "%s %s не входит в управляющую подсеть %s" % (
                            vip_name, value, management_net),
                        "%s %s is not in the management subnet %s" % (
                            vip_name, value, management_net),
                    ),
                ))
            elif management_net.prefixlen < 31 and ip_obj in (
                    management_net.network_address, management_net.broadcast_address):
                errors.append("%s: %s — %s" % (
                    _node_label(df, 1), cell,
                    vmsg(
                        "%s %s является адресом сети или широковещательным" % (vip_name, value),
                        "%s %s is a network or broadcast address" % (vip_name, value),
                    ),
                ))

        if str(ip_obj) in all_iface_ips:
            allowed_here = single_base_mgmt_ip == str(ip_obj)
            if not allowed_here:
                owners = all_iface_ips[str(ip_obj)]
                errors.append("%s: %s — %s" % (
                    _node_label(df, 1), cell,
                    vmsg(
                        "%s %s совпадает с адресом узла: %s" % (
                            vip_name, value,
                            ", ".join("%s (нода %s)" % (c, n) for n, c, _ in owners)),
                        "%s %s matches a node address: %s" % (
                            vip_name, value,
                            ", ".join("%s (node %s)" % (c, n) for n, c, _ in owners)),
                    ),
                ))
        if str(ip_obj) in all_gateways:
            owners = all_gateways[str(ip_obj)]
            errors.append("%s: %s — %s" % (
                _node_label(df, 1), cell,
                vmsg(
                    "%s %s совпадает со шлюзом: %s" % (
                        vip_name, value,
                        ", ".join("%s (нода %s)" % (c, n) for n, c in owners)),
                    "%s %s matches a gateway: %s" % (
                        vip_name, value,
                        ", ".join("%s (node %s)" % (c, n) for n, c in owners)),
                ),
            ))

    if bonds_enabled:
        for n in active:
            label = _node_label(df, n)
            members = []
            for bond_name, r_int1, r_int2, r_mode, r_tags in BOND_ROWS:
                int1 = _node(df, n, r_int1)
                int2 = _node(df, n, r_int2)
                mode = _node(df, n, r_mode)
                tags = [_node(df, n, row) for row in r_tags]
                if not any([int1, int2, mode] + tags):
                    continue

                missing = []
                if not int1:
                    missing.append("int1")
                if not int2:
                    missing.append("int2")
                if not mode:
                    missing.append("mode")
                if missing:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_int1),
                        vmsg(
                            "%s заполнен частично, отсутствуют: %s" % (
                                bond_name, ", ".join(missing)),
                            "%s is partially filled, missing: %s" % (
                                bond_name, ", ".join(missing)),
                        ),
                    ))

                if int1 and int2 and int1 == int2:
                    errors.append("%s: %s — %s" % (
                        label, _cell(n, r_int2),
                        vmsg("%s: int1 и int2 совпадают" % bond_name,
                             "%s: int1 and int2 are equal" % bond_name),
                    ))
                for member in (int1, int2):
                    if not member:
                        continue
                    if not _ifname_ok(member):
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, r_int1),
                            vmsg(
                                "%s: недопустимое имя интерфейса «%s»" % (bond_name, member),
                                "%s: invalid interface name «%s»" % (bond_name, member),
                            ),
                        ))
                    members.append(member)

                if mode:
                    mode_value = _int_value(mode)
                    if mode_value is None or mode_value not in allowed.bond_modes:
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, r_mode),
                            vmsg(
                                "%s: недопустимый mode «%s»; допустимо: %s" % (
                                    bond_name, mode,
                                    ", ".join(str(x) for x in sorted(allowed.bond_modes))),
                                "%s: invalid mode «%s»; allowed: %s" % (
                                    bond_name, mode,
                                    ", ".join(str(x) for x in sorted(allowed.bond_modes))),
                            ),
                        ))

                seen_tags = []
                for tag_row, tag in zip(r_tags, tags):
                    if not tag:
                        continue
                    tag_value = _int_value(tag)
                    if tag_value is None or not 1 <= tag_value <= 4094:
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, tag_row),
                            vmsg(
                                "%s: VLAN-тег «%s» должен быть целым 1–4094" % (bond_name, tag),
                                "%s: VLAN tag «%s» must be an integer 1–4094" % (bond_name, tag),
                            ),
                        ))
                    elif tag_value in seen_tags:
                        errors.append("%s: %s — %s" % (
                            label, _cell(n, tag_row),
                            vmsg(
                                "%s: VLAN-тег %s повторяется" % (bond_name, tag_value),
                                "%s: VLAN tag %s is duplicated" % (bond_name, tag_value),
                            ),
                        ))
                    else:
                        seen_tags.append(tag_value)

            duplicates = sorted({x for x in members if members.count(x) > 1})
            for member in duplicates:
                errors.append("%s: %s — %s" % (
                    label, vmsg("bond", "bond"),
                    vmsg(
                        "интерфейс %s входит в несколько bond'ов или указан дважды" % member,
                        "interface %s is used in several bonds or specified twice" % member,
                    ),
                ))
    else:
        for n in active:
            filled = [_cell(n, row) for _, r_int1, r_int2, r_mode, r_tags in BOND_ROWS
                      for row in (r_int1, r_int2, r_mode) + r_tags
                      if _node(df, n, row)]
            if filled:
                warnings.append("%s: %s — %s" % (
                    _node_label(df, n), ", ".join(filled),
                    vmsg(
                        "bonds=no, параметры bond заполнены и будут проигнорированы (оставлены как пример)",
                        "bonds=no, bond parameters are filled and will be ignored (kept as an example)",
                    ),
                ))

    return errors, warnings


# ============================================================================
# ОСНОВНАЯ ЛОГИКА / MAIN LOGIC
# ============================================================================

def read_excel(excel_file, excel_sheet):
    #
    # Прочесть параметры AF4, и вернуть в виде таблицы
    #

    # Генерируем список колонок от node1 до node30
    node_columns = [f'node{i}' for i in range(1, 31)]
    
    # Полный список колонок: param + все node
    columns = ['param'] + node_columns
    
    # открываем файл Excel, и загружаем лист из него
    data = pd.read_excel(excel_file, sheet_name=excel_sheet)
    df = pd.DataFrame(data, columns=columns)
    #print(df)
    return df

def dns(df):
    #
    # DNS
    #
    cmd = []
    cmd.append("\n# " + t("dns_setup"))
    if (df.iloc[31]['node1'] != ""):
        cmd.append('echo "nameserver ' + df.iloc[31]['node1'] + '" > /etc/resolv.conf')
        if (df.iloc[31]['node2'] != ""):
            cmd.append('echo "nameserver ' + df.iloc[31]['node2'] + '" >> /etc/resolv.conf')
            if (df.iloc[31]['node3'] != ""):
                cmd.append('echo "nameserver ' + df.iloc[31]['node3'] + '" >> /etc/resolv.conf')
    return(cmd)

def ntp(df):
    #
    # NTP
    #
    cmd = []
    if (df.iloc[29]['node1'] != ""):
        cmd.append("\n# " + t("ntp_setup"))
        cmd.append('wsc -c "dhcp set ntp_servers false"')
        cmd.append('wsc -c "ntp add ' + df.iloc[29]['node1'] + '"')
        if (df.iloc[29]['node2'] != ""):
            cmd.append('wsc -c "ntp add ' + df.iloc[29]['node2'] + '"')
            if (df.iloc[29]['node3'] != ""):
                cmd.append('wsc -c "ntp add ' + df.iloc[29]['node3'] + '"')
    return(cmd)

def timezone(df):
    cmd = []
    cmd.append('wsc -c "timezone ' + df.iloc[35]['param'] + '"')
    return(cmd)

def vip(df):
    #
    # VIP
    #
    cmd = []
    cmd.append('wsc -c "vip set monitoring ' + df.iloc[32]['node1'] + '"')
    cmd.append('wsc -c "vip set manage ' + df.iloc[33]['node1'] + '"')
    cmd.append('wsc -c "vip set border ' + df.iloc[34]['node1'] + '"')
    return(cmd)

def get_af_nodes(df):
    #
    # получаем данные по всем узлам
    #

    global af_nodes
    af_nodes = []
    for x in range(1, 31):
        af_nodes.append(AF_nodes(node_role=str(df.iloc[0]["node"+str(x)]),
                              ssh_password=str(df.iloc[1]["node" + str(x)]),
                              hostname=str(df.iloc[2]["node" + str(x)]),
                              eth0_name=str(df.iloc[3]["node" + str(x)]),
                              eth0_ip=str(df.iloc[4]["node" + str(x)]),
                              eth0_netmask=str(df.iloc[5]["node" + str(x)]),
                              eth0_gw=str(df.iloc[6]["node" + str(x)]),
                              eth0_role=str(df.iloc[7]["node" + str(x)]),
                              eth0_mode=str(df.iloc[8]["node" + str(x)]),
                              eth1_name=str(df.iloc[9]["node" + str(x)]),
                              eth1_ip=str(df.iloc[10]["node" + str(x)]),
                              eth1_netmask=str(df.iloc[11]["node" + str(x)]),
                              eth1_gw=str(df.iloc[12]["node" + str(x)]),
                              eth1_role=str(df.iloc[13]["node" + str(x)]),
                              eth1_mode=str(df.iloc[14]["node" + str(x)]),
                              eth2_name=str(df.iloc[15]["node" + str(x)]),
                              eth2_ip=str(df.iloc[16]["node" + str(x)]),
                              eth2_netmask=str(df.iloc[17]["node" + str(x)]),
                              eth2_gw=str(df.iloc[18]["node" + str(x)]),
                              eth2_role=str(df.iloc[19]["node" + str(x)]),
                              eth2_mode=str(df.iloc[20]["node" + str(x)]),
                              eth3_name=str(df.iloc[21]["node" + str(x)]),
                              eth3_ip=str(df.iloc[22]["node" + str(x)]),
                              eth3_netmask=str(df.iloc[23]["node" + str(x)]),
                              eth3_gw=str(df.iloc[24]["node" + str(x)]),
                              eth3_role=str(df.iloc[25]["node" + str(x)]),
                              eth3_mode=str(df.iloc[26]["node" + str(x)]),
                              node_dgw=str(df.iloc[27]["node" + str(x)]),
                              bond0_int1=str(df.iloc[38]["node" + str(x)]), 
                              bond0_int2=str(df.iloc[39]["node" + str(x)]), 
                              bond0_mode=str(df.iloc[40]["node" + str(x)]), 
                              bond0_tag1=str(df.iloc[41]["node" + str(x)]), 
                              bond0_tag2=str(df.iloc[42]["node" + str(x)]), 
                              bond0_tag3=str(df.iloc[43]["node" + str(x)]), 
                              bond0_tag4=str(df.iloc[44]["node" + str(x)]), 
                              bond1_int1=str(df.iloc[45]["node" + str(x)]), 
                              bond1_int2=str(df.iloc[46]["node" + str(x)]), 
                              bond1_mode=str(df.iloc[47]["node" + str(x)]), 
                              bond1_tag1=str(df.iloc[48]["node" + str(x)]), 
                              bond1_tag2=str(df.iloc[49]["node" + str(x)]), 
                              bond1_tag3=str(df.iloc[50]["node" + str(x)]), 
                              bond1_tag4=str(df.iloc[51]["node" + str(x)]), 
                              bond2_int1=str(df.iloc[52]["node" + str(x)]), 
                              bond2_int2=str(df.iloc[53]["node" + str(x)]), 
                              bond2_mode=str(df.iloc[54]["node" + str(x)]), 
                              bond2_tag1=str(df.iloc[55]["node" + str(x)]), 
                              bond2_tag2=str(df.iloc[56]["node" + str(x)]), 
                              bond2_tag3=str(df.iloc[57]["node" + str(x)]), 
                              bond2_tag4=str(df.iloc[58]["node" + str(x)]), 
                              bond3_int1=str(df.iloc[59]["node" + str(x)]), 
                              bond3_int2=str(df.iloc[60]["node" + str(x)]), 
                              bond3_mode=str(df.iloc[61]["node" + str(x)]), 
                              bond3_tag1=str(df.iloc[62]["node" + str(x)]), 
                              bond3_tag2=str(df.iloc[63]["node" + str(x)]), 
                              bond3_tag3=str(df.iloc[64]["node" + str(x)]), 
                              bond3_tag4=str(df.iloc[65]["node" + str(x)])))

@dataclass
class AF_nodes:
    """Узел AF"""
    node_role: str
    hostname: str
    ssh_password: str
    node_dgw: str
    eth0_name: str
    eth1_name: str
    eth2_name: str
    eth3_name: str
    eth0_ip: str
    eth0_netmask: str
    eth0_gw: str
    eth0_role: str
    eth0_mode: str
    eth1_ip: str
    eth1_netmask: str
    eth1_gw: str
    eth1_role: str
    eth1_mode: str
    eth2_ip: str
    eth2_netmask: str
    eth2_gw: str
    eth2_role: str
    eth2_mode: str
    eth3_ip: str
    eth3_netmask: str
    eth3_gw: str
    eth3_role: str
    eth3_mode: str
    bond0_int1: str
    bond0_int2: str
    bond0_mode: str
    bond0_tag1: str
    bond0_tag2: str
    bond0_tag3: str
    bond0_tag4: str
    bond1_int1: str
    bond1_int2: str
    bond1_mode: str
    bond1_tag1: str
    bond1_tag2: str
    bond1_tag3: str
    bond1_tag4: str
    bond2_int1: str
    bond2_int2: str
    bond2_mode: str
    bond2_tag1: str
    bond2_tag2: str
    bond2_tag3: str
    bond2_tag4: str
    bond3_int1: str
    bond3_int2: str
    bond3_mode: str
    bond3_tag1: str
    bond3_tag2: str
    bond3_tag3: str
    bond3_tag4: str



def get_ip(node: AF_nodes, eth_role):
    #
    # получить IP-адрес интерфейса с указанной ролью
    #
    match eth_role:
        case node.eth0_role:
            return node.eth0_ip, node.eth0_name, node.eth0_netmask, node.eth0_gw
        case node.eth1_role:
            return node.eth1_ip, node.eth1_name, node.eth1_netmask, node.eth1_gw
        case node.eth2_role:
            return node.eth2_ip, node.eth2_name, node.eth2_netmask, node.eth2_gw
        case node.eth3_role:
            return node.eth3_ip, node.eth3_name, node.eth3_netmask, node.eth3_gw
        case _:
            return "None","None","None","None"

def create_config(df):
    clstr = []
    cmd = []
    hstn = []

    i = len(af_nodes)
    while i != 0:
        i -= 1
        tasks = []
        if (af_nodes[i].node_role == ""):
            continue
            #break
        elif (len(af_nodes[i].node_role) > 0 and (af_nodes[i].ssh_password == "" or af_nodes[i].hostname == "")):
            print(t("error_fill_fields"))
            exit(1)
        else:
            cmd.append('\n#\n# COMMANDS FOR ' + str(i+1) + ' NODE\n#')
            cmd.append('# ' + t("enter_os"))
            cmd.append('sudo su')
            cluster_ip = get_ip(af_nodes[i], "CLUSTER")[0]
            if cluster_ip == "None":
                print(t("error_no_cluster"))
                exit(1)
            mgmt_ip, mgmt_eth, mgmt_mask, mgmt_gw = get_ip(af_nodes[i], "MGMT")
            if (mgmt_ip == "None"):
                mgmt_ip, mgmt_eth, mgmt_mask, mgmt_gw = get_ip(af_nodes[i], "WAN")
                if (mgmt_ip == "None"):
                    print(t("error_no_mgmt"))
                    exit(1)

            #Настраиваем бонды, если надо
            if df.iloc[37]['param'] == 'yes':
                #(bond_name,bond_int1,bond_int2,bond_mode,bond_tag1,bond_tag2,bond_tag3,bond_tag4)
                for bond_num in range(4):  # bond0, bond1, bond2, bond3
                    result = bonds(
                        bond_name=f'bond{bond_num}',
                        bond_int1=getattr(af_nodes[i], f'bond{bond_num}_int1'),
                        bond_int2=getattr(af_nodes[i], f'bond{bond_num}_int2'),
                        bond_mode=getattr(af_nodes[i], f'bond{bond_num}_mode'),
                        bond_tag1=getattr(af_nodes[i], f'bond{bond_num}_tag1'),
                        bond_tag2=getattr(af_nodes[i], f'bond{bond_num}_tag2'),
                        bond_tag3=getattr(af_nodes[i], f'bond{bond_num}_tag3'),
                        bond_tag4=getattr(af_nodes[i], f'bond{bond_num}_tag4')
                    )
                    cmd += result
                    tasks += result
            cmd.append('# '+ t("configure_mgmt"))
            cmd.append("ifconfig " + mgmt_eth + " up")
            cmd.append("ip a add " + mgmt_ip + "/" + mgmt_mask + " dev " + mgmt_eth)
            if (len(mgmt_gw) > 0):
                cmd.append("ip route add default via " + mgmt_gw)
            cmd.append('#\n# ' + t("connect_ssh")  + mgmt_ip + ":22013")
            cmd.append('sudo su')
            # cmd.append('# устанавливаем tmux, из-под которого будем работать (желательно изучить работу с ним)')
            cmd.append('# ' +t("start_tmux"))

            #Отключаем cloud-init
            if df.iloc[36]['param'] == 'yes':
                cmd.append('# отключаем cloud-init')
                cmd.append('touch /etc/cloud/cloud-init.disabled')
                tasks.append('touch /etc/cloud/cloud-init.disabled')
                cmd.append('# отключаем автоматическое управление сетевыми интерфейсами в cloud-init')
                cmd.append('mkdir -p /etc/cloud/cloud.cfg.d')
                tasks.append('mkdir -p /etc/cloud/cloud.cfg.d')
                cmd.append('echo "network: {config: disabled}" > /etc/cloud/cloud.cfg.d/98-disable-network-config.cfg')
                tasks.append('echo "network: {config: disabled}" > /etc/cloud/cloud.cfg.d/98-disable-network-config.cfg')
            cmd.append('# ' + t("set_vip"))
            cmd += vip(df)
            #Тут GW выбирается по роли интерфейса, старая версия
            #gwint = df.iloc[23]['param']
            # eth0, eth1, eth2, eth3 = [],[],[],[]
            for eth_num in range(4):  # eth0, eth1, eth2, eth3
                result = eth(
                    ip_addr=getattr(af_nodes[i], f'eth{eth_num}_ip'),
                    mask=getattr(af_nodes[i], f'eth{eth_num}_netmask'), 
                    gw=getattr(af_nodes[i], f'eth{eth_num}_gw'),
                    role=getattr(af_nodes[i], f'eth{eth_num}_role'),
                    ethN=getattr(af_nodes[i], f'eth{eth_num}_name'),
                    mode=getattr(af_nodes[i], f'eth{eth_num}_mode'),
                    gwint=af_nodes[i].node_dgw
                )
                cmd.extend(result)
                tasks.extend(result)

            #Ищем роль и ван и LAN на воркер или base-worker или на base ноде, а если LAN нет, то добавляем роль LAN к интерфейсу с ролью WAN
            if af_nodes[i].node_role == 'worker' or af_nodes[i].node_role == 'base-worker' or af_nodes[i].node_role == 'base':
                wan_found = False
                lan_object_name = None
                mgmt_object_name = None
                wan_object_name = None  # Добавляем переменную для хранения имени интерфейса с ролью WAN

                # Проверяем все eth интерфейсы на ноде
                for j in range(4):
                    role_key = f"eth{j}_role"
                    name_key = f"eth{j}_name"

                    role_value = getattr(af_nodes[i], role_key, None)  # Получаем значение атрибута role
                    name_value = getattr(af_nodes[i], name_key, None)  # Получаем значение атрибута name

                    if role_value == "WAN":
                        wan_found = True
                        wan_object_name = name_value  # Сохраняем имя интерфейса с ролью WAN
                    elif (role_value == "LAN") and lan_object_name is None:
                        lan_object_name = name_value
                    elif (role_value == "MGMT") and mgmt_object_name is None:
                        mgmt_object_name = name_value

                # Если WAN не найден, добавляем роль WAN к интерфейсу с ролью LAN, если такого нет, то к MGMT
                if not wan_found:
                    if lan_object_name:
                        cmd.append('wsc -c "if set ' + lan_object_name + ' role WAN"')
                        tasks.append('wsc -c "if set ' + lan_object_name + ' role WAN"')
                    elif mgmt_object_name:
                        cmd.append('wsc -c "if set ' + mgmt_object_name + ' role WAN"')
                        tasks.append('wsc -c "if set ' + mgmt_object_name + ' role WAN"')
                        cmd.append('wsc -c "if set ' + mgmt_object_name + ' role LAN"')
                        tasks.append('wsc -c "if set ' + mgmt_object_name + ' role LAN"')
                # Если WAN есть, а LAN нет, добавляем роль LAN к интерфейсу WAN
                elif wan_found and not lan_object_name:
                    cmd.append('wsc -c "if set ' + wan_object_name + ' role LAN"')
                    tasks.append('wsc -c "if set ' + wan_object_name + ' role LAN"')

            cmd += dns(df)
            ntp_str = ntp(df)
            if (len(ntp_str) > 1):
                cmd += ntp_str
            cmd.append('\n# ' + t("set_hostname"))
            hstn.append('echo "' + cluster_ip + " " + af_nodes[i].hostname + '" >> /etc/hosts')
            cmd.append('hostnamectl set-hostname ' + af_nodes[i].hostname)
            tasks.append('hostnamectl set-hostname ' + af_nodes[i].hostname)
            if i != 0:
                cmd.append('echo "127.0.0.1 localhost" > /etc/hosts')
                tasks.append('echo "127.0.0.1 localhost" > /etc/hosts')
                cmd.append('echo "127.0.1.1 ' + af_nodes[i].hostname + '" >> /etc/hosts')
                tasks.append('echo "127.0.1.1 ' + af_nodes[i].hostname + '" >> /etc/hosts')
                cmd.append('echo "'+ cluster_ip + " " + af_nodes[i].hostname + '" >> /etc/hosts')
                tasks.append('echo "'+ cluster_ip + " " + af_nodes[i].hostname + '" >> /etc/hosts')
            cmd.append('# ' + t("set_timezone"))
            cmd += timezone(df)

            cmd.append('\n#\n# ' + t("commit_warning") + '\n#')
            cmd.append('wsc -c "config commit"')
            # commands.append('wsc -c "config commit"')

            role = ""
            if (af_nodes[i].node_role == "base-worker" or af_nodes[i].node_role == "base"):
                if (i == 0 or i == 1):
                    role = "master,worker-backend,postgresql,rabbitmq,minio,clickhouse"
                # если 5 узлов с ролью управления
                elif (i == 3 or i == 4) and (af_nodes[4].node_role == "base-worker" or af_nodes[4].node_role == "base"):
                    role = "master,worker-backend,postgresql,rabbitmq,minio,clickhouse"
                else:
                    role = "master,worker-backend,postgresql,rabbitmq,minio"
            elif (af_nodes[i].node_role == "worker"):
                role = "worker-traffic"
            if (af_nodes[i].node_role == "base-worker"):
                role = role + ",worker-traffic"

            clstr.append('wsc -c \'inventory node set ' + af_nodes[i].hostname + ' cluster_ip ' + cluster_ip + ' role ' + role + ' port 22013 user_name pt user_password ' +
                       af_nodes[i].ssh_password + ' sudo_password ' + af_nodes[i].ssh_password + '\'')
            # поскольку внизу массив clstr читаем с конца, то здесь обратный порядок (в начале set, потом add)
            clstr.append('wsc -c "inventory node add ' + af_nodes[i].hostname + '"')

            if (i != 0):
                #cmd.append('exit\nEOF\'\n')
                cmd.append('exit')
            if(i == 0):
                if (len(hstn) >= 1):
                    cmd.append('echo "127.0.0.1 localhost" > /etc/hosts')
                    tasks.append('echo "127.0.0.1 localhost" > /etc/hosts')
                    cmd.append('echo "127.0.1.1 ' + af_nodes[i].hostname + '" >> /etc/hosts')
                    tasks.append('echo "127.0.1.1 ' + af_nodes[i].hostname + '" >> /etc/hosts')
                    cmd += hstn
                    tasks += hstn
                cmd.append('\n\n# ' + t("configure_roles"))
                cmd.append("# " + t("password_warning")+ "\" inventory node del <name> force\"")
                cmd.append("# "+ t("clickhouse_warning"))

                # добавляем узлы в кластер с base по worker (читаем массив clstr с конца)
                k = len(clstr)
                while k != 0:
                    k -= 1
                    cmd.append(clstr[k])
                    tasks.append(clstr[k])
                cmd.append('wsc -c "inventory check"')
                cmd.append('wsc -c "inventory node list"')
                cmd.append('\n\n# '+ t("install_infra"))
                if (len(ntp_str) != 0):
                    cmd.append('/var/pt/infra/current/install.sh')
                else:
                    cmd.append('# ' + t("ntp_missing"))
                    cmd.append('/var/pt/infra/current/install.sh --without-ntp')
                cmd.append('# ' +t("install_grafana"))
                cmd.append('/var/pt/infra/current/install.sh --action=add_monitoring')
                #cmd.append('wsc -c "config commit"')
                cmd.append('# ' + t("install_af"))
                cmd.append('/var/pt/ptaf-deploy/current/install.sh')

                cmd.append('#\n#\n# ' + t("install_success"))
                cmd.append('# ' +t("ui_login"))
                cmd.append('# https://' + df.iloc[32]['node1'])
                cmd.append('# ' + t("grafana_access"))
                cmd.append('# https://' + df.iloc[32]['node1'] + ":3000")

        playbook_path = 'playbook.yaml'
        with open(playbook_path, 'r', encoding='utf-8') as f:
            playbook = yaml.safe_load(f) or []
        all_commands = []        
        filtered_commands = [task for task in tasks if not task.strip().startswith("#")]
        all_commands.extend(filtered_commands)

        directives = [
        {"name": f"Run command: {command}",
         "shell": command}
        for command in all_commands
        ]
        # Формируем структуру плейбука
        playb = {
            "name": f"Execute commands on node {af_nodes[i].hostname}" ,
            "hosts": af_nodes[i].hostname,
            "tasks": directives
        }
        playbook.insert(1, playb)
#        playbook.append(playb)

        # Сохраняем плейбук в YAML-файл
        with open(playbook_path, "w", encoding="utf-8") as f:
            yaml.dump(playbook, f, default_flow_style=False, allow_unicode=True)

    return(cmd)

def bonds(bond_name, bond_int1, bond_int2, bond_mode, bond_tag1, bond_tag2, bond_tag3, bond_tag4):
    cmd = []
    
    # Проверяем наличие параметров
    has_int1 = bond_int1 != ""
    has_int2 = bond_int2 != ""
    has_mode = bond_mode != ""
    
    # Если все три параметра отсутствуют - это норма
    if not has_int1 and not has_int2 and not has_mode:
        return cmd  # возвращаем пустой список
    
    # хотя бы один параметр, но не  три - кривой бонд
    if not (has_int1 and has_int2 and has_mode):
        missing = []
        if not has_int1: missing.append("bond_int1")
        if not has_int2: missing.append("bond_int2")
        if not has_mode: missing.append("bond_mode")
        raise ValueError(f"{t('error_bond_params')} {bond_name}: {', '.join(missing)}")
    
    # Если все три параметра есть - настраиваем бонд
    cmd.append('# ' + t("bond_setup") + bond_name)
    cmd.append(f'wsc -c "if bond {bond_name[-1]} {bond_int1} {bond_int2}"')
    cmd.append(f'wsc -c "if set {bond_name} slaves {bond_int1} {bond_int2}"')
    cmd.append(f'wsc -c "if set {bond_name} mode {bond_mode}"')
    
    if (bond_tag1 != "") or (bond_tag2 != "") or (bond_tag3 != "") or (bond_tag4 != ""):
        cmd.append(f'wsc -c "if vlan {bond_name} {bond_tag1} {bond_tag2} {bond_tag3} {bond_tag4}"')
    
    return cmd


def eth(ip_addr,mask,gw,role,ethN,mode,gwint):
    #
    # настройка интерфейсов и маршрутов (только static)
    #

    cmd = []

    if ip_addr == "":
        return cmd

    if mode != "static":
        raise ValueError(f"interface {ethN}: mode must be static")

    cmd.append('# ' + t("configure_interface") + role)
    # если роль текущего интерфейса = интерфейсу на который вешаем дефолтный GW
    if role == gwint:
        if gw != "":
            cmd.append('wsc -c "dhcp set routers false"')
        cmd.append('wsc -c "if set ' + ethN + ' inet_method static inet_address ' + ip_addr + " inet_netmask " + mask + " inet_gateway " + gw + '"')
        if role == "WAN" or role == "LAN":
            cmd.append('wsc -c "if set ' + ethN + ' role ' + gwint +'"')
    else:
        cmd.append('wsc -c "if set ' + ethN + ' inet_method static inet_address ' + ip_addr + " inet_netmask " + mask + " inet_gateway none" + '"')
        if role == "WAN" or role == "CLUSTER" or role == "LAN":
            cmd.append('wsc -c "if set ' + ethN + ' role ' + role + '"')
    return cmd

def generate_inventory(af_nodes, output_file="inventory.yaml"):
    """
    Генерирует файл inventory.yaml из списка узлов af_nodes.
    
    :param af_nodes: Список объектов узлов, содержащих атрибуты:
                     - hostname (имя узла)
                     - ethX_role (роль интерфейса)
                     - ethX_ip (IP-адрес интерфейса)
                     - ssh_password (пароль для SSH)
    :param output_file: Имя выходного файла для сохранения inventory (по умолчанию "inventory.yaml").
    """
    # Проверяем, что список узлов не пуст
    if not af_nodes:
        raise ValueError(t("empty_nodes"))

    # Вспомогательная функция для нахождения IP интерфейса с ролью "CLUSTER"
    def get_cluster_ip(node):
        for i in range(4):
            role_key = f"eth{i}_role"
            ip_key = f"eth{i}_ip"

            role_value = getattr(node, role_key, None)  # Роль интерфейса
            ip_value = getattr(node, ip_key, None)      # IP интерфейса

            if role_value == "CLUSTER" and ip_value:
                return ip_value
        return None

    # Фильтрация узлов с валидными параметрами
    def valid_node(node):
        return all([
            getattr(node, "hostname", None),
            get_cluster_ip(node),  # Проверяем наличие IP для интерфейса с ролью "CLUSTER"
            getattr(node, "ssh_password", None)
        ])

    # Разделение узлов на группы
    group1 = [node for node in af_nodes[1:] if valid_node(node)]  # Все узлы кроме первого
    group2 = [node for node in af_nodes[:1] if valid_node(node)]  # Только первый узел

    # Формируем структуру inventory
    inventory = {
        "all": {
            "children": {
                "group1": {
                    "host_key_checking": "false",
                    "hosts": {
                        node.hostname: {
                            "ansible_host": get_cluster_ip(node),
                            "ansible_user": "pt",
                            "ansible_ssh_pass": node.ssh_password,
                            "ansible_port": 22013,
                        }
                        for node in group1
                    },
                    "vars": {
                        "ansible_become" : 'true',
                        "ansible_become_method" : "sudo",
                        "ansible_become_pass": "{{ ansible_ssh_pass }}",
                        "ansible_ssh_common_args": '-o StrictHostKeyChecking=no'
                    },
                },
                "group2": {
                    "hosts": {
                        node.hostname: {
                            "ansible_connection": "local"
                        }
                        for node in group2                        
                    }
                },
            },
        },
    }

    # Сохраняем структуру в YAML-файл
    with open(output_file, "w", encoding="utf-8") as f:
        yaml.dump(inventory, f, default_flow_style=False, allow_unicode=True)

def generate_commands_playbook(output_file="playbook.yaml", *functions):
    """
    Выполняет переданные функции, собирает команды из них (игнорирует комментарии) и создает Ansible плейбук.

    :param output_file: Имя выходного файла для плейбука (по умолчанию "playbook.yaml").
    :param functions: Функции, возвращающие списки команд.
    """
    playbook_path = 'playbook.yaml'
    with open(playbook_path, 'r', encoding='utf-8') as f:
        playbook = yaml.safe_load(f) or []
    # Список для всех команд
    all_commands = []
    # Вызываем каждую функцию и добавляем её команды в общий список
    for func in functions:
        commands = func()
        if not isinstance(commands, list):
            raise ValueError(f"{func.__name__} {t('invalid_function')}")
        # Исключаем комментарии, начинающиеся с #
        filtered_commands = [cmd for cmd in commands if not cmd.strip().startswith("#")]
        all_commands.extend(filtered_commands)

    # Проверяем, что список команд не пуст
    if not all_commands:
        raise ValueError(t("no_commands"))

    # Формируем задачи для плейбука
    directives = [
        {"name": f"Run command: {command}",
         "shell": command}
        for command in all_commands
    ]
    directives.append({"name": "Commit configuration changes force",
         "shell": 'wsc -c "config commit force" 2>/dev/null || true'})
    directives.append({"name": "Commit configuration changes",
         "shell": 'wsc -c "config commit"'})
    # Формируем структуру плейбука
    structure = {
        "name": "Execute commands on nodes",
        "hosts": "all",
        "tasks": directives
    }
    playbook.append(structure)

    # Сохраняем плейбук в YAML-файл
    with open(output_file, "w", encoding="utf-8") as f:
        yaml.dump(playbook, f, default_flow_style=False, allow_unicode=True)

def generate_commands_playbook_check(af_nodes):
    playbook_path = 'playbook.yaml'

    # Загрузка существующего плейбука или создание нового
    with open(playbook_path, 'r', encoding='utf-8') as f:
        playbook = yaml.safe_load(f) or []

    # Команды для добавления в плейбук
    directives = [
        {
            "name": "Run command: wsc -c 'inventory check'",
            "shell": 'wsc -c "inventory check"',
            "register": "result"
        },
        {
            "name": "Show status inventory check",
            "debug": {
                "var": "result"
            }
        },
        {
            "name": "Run command: wsc -c 'inventory node list'",
            "shell": 'wsc -c "inventory node list"',
            "register": "result"
        },
        {
            "name": "Show status inventory node list",
            "debug": {
                "var": "result"
            }
        }
    ]

    # Формируем структуру нового плейбука
    playb = {
        "name": f"Check inventory and node list on {af_nodes[0].hostname}",
        "hosts": af_nodes[0].hostname,
        "tasks": directives
    }
    playbook.append(playb)

    # Сохраняем плейбук в YAML-файл
    with open(playbook_path, "w", encoding="utf-8") as f:
        yaml.dump(playbook, f, default_flow_style=False, allow_unicode=True, sort_keys=False)

def rmwsc():
    playbook_path = 'playbook.yaml'
    
    playbook = []

    directives = [
    {
        "name": "Remove wsc'",
        "shell": 'rm /opt/ptaf/conf/wsc/config.sqlite3 2>/dev/null || true',
        "tags":"rmwsc"
    }
    ]

    # Формируем структуру нового плейбука
    playb = {
        "name": f"Clean wsc sql from all nodes",
        "hosts": "all",
        "tasks": directives
    }
    playbook.append(playb)

    # Сохраняем плейбук в YAML-файл
    with open(playbook_path, "w", encoding="utf-8") as f:
        yaml.dump(playbook, f, default_flow_style=False, allow_unicode=True, sort_keys=False)


def main():
    # читаем параметры
    parser = argparse.ArgumentParser(prog="conf.py", prefix_chars="-", description="Конфигуратор конфигов для AF4", usage="conf.py -e ""AF4_conf.xlsx"" -s ""Sheet1""")
    parser.add_argument("-e", "--excel", help="Excel file name", type=str, required=False)
    parser.add_argument("-s", "--sheet", help="Excel Sheet name", type=str, default="Sheet1", required=False)
    args = parser.parse_args()
    
    if not args.excel:
        # ищем все xlsx файлы в текущей директории
        files = glob.glob("*.xlsx")

        if not files:
            print("No .xlsx files found in current directory!")
            exit(1)

        # выводим список
        print("Select Excel file:")
        for i, file in enumerate(files, start=1):
            print(f"{i}. {file}")

        # выбор пользователя
        while True:
            try:
                choice = int(input("Enter file number: "))
                if 1 <= choice <= len(files):
                    args.excel = files[choice - 1]
                    break
                else:
                    print("Invalid number, try again.")
            except ValueError:
                print("Please enter a number.")

    from pathlib import Path

    global LANG
    filename = Path(args.excel).stem

    if filename.endswith("_en"):
        LANG = "en"
    else:
        LANG = "ru"

    # загружаем Excel-файл
    df = read_excel(args.excel, args.sheet)

    # заменить NaN на ""
    df = df.fillna("")

    # ---- ПРОВЕРКИ: выполняются до любой генерации файлов ----
    warnings = []
    try:
        allowed = read_check_vars(args.excel)
        errors, warnings = validate_config(df, allowed)
    except ConfigError as exc:
        errors = [str(exc)]

    if warnings:
        print()
        print(vmsg("Предупреждения:", "Warnings:"))
        for warning in warnings:
            print("  ! " + warning)

    if errors:
        print()
        print(vmsg(
            "Найдены ошибки в конфигурации. Конфиг НЕ будет сгенерирован:",
            "Configuration errors found. The config will NOT be generated:",
        ))
        for err in errors:
            print("  - " + err)
        print()
        print(vmsg(
            "Старые inventory.yaml/playbook.yaml/readme.txt/*.txt не изменены "
            "и могут быть от прошлого запуска.",
            "Existing inventory.yaml/playbook.yaml/readme.txt/*.txt were left "
            "untouched and may be from a previous run.",
        ))
        sys.exit(1)
    # ---- КОНЕЦ ПРОВЕРОК ----

    # получить узлы
    get_af_nodes(df)

    # print(af_nodes[3].__dict__)

    
    generate_inventory(af_nodes)
    rmwsc()
    generate_commands_playbook("playbook.yaml",
                           lambda: vip(df),
                           lambda: ntp(df),
                           lambda: dns(df),
                           lambda: timezone(df))
        
    cmd = []
    cmd += create_config(df)
    generate_commands_playbook_check(af_nodes)
    
    # получить имя excel-файла
    from pathlib import Path
    filename = Path(args.excel).stem
    # распечатать команды
    with open(filename + ".txt", "w", encoding="utf-8", newline='\n') as txt_file:
        for line in cmd:
            txt_file.write(line + "\n")

    README = {
    "ru": f"""
Команды для ручной установки можно посмотреть в файлике {filename}.txt
Для автоматической установки: 
    1. Назначить адреса на кластерных интерфейсах нод типа такого: ifconfig <interface_name> up; ip a add <IP>/<netmask> dev <interface_name>
    2. Файлики inventory.yaml и playbook.yaml положить на первую базовую ноду
    3. Активировать виртуальную среду: source /opt/ptaf/pywsc/bin/activate 
    4. Проверить, что все узлы доступны по кластерным интерфейсам: ansible all -i ./inventory.yaml -m ping
    5. Запустить ансибл:
     Если у вас настроены бонды или вы хотите сохранить настройки wsc запустите:
        ansible-playbook -i inventory.yaml playbook.yaml --skip-tags rmwsc

     Стандартный запуск:
        ansible-playbook -i inventory.yaml playbook.yaml
    6. Если ансибл упал на этапе config commit, то можно попробовать ещё раз: ansible-playbook -i inventory.yaml playbook.yaml --start-at-task "Commit configuration changes"
    7. Деактивируем виртуальную среду: deactivate
    8. Profit!
Дальше запустить инфру, мониторинг и деплой:
    /var/pt/infra/current/install.sh
    /var/pt/infra/current/install.sh --action=add_monitoring
    /var/pt/ptaf-deploy/current/install.sh

Если установка завершилась без ошибок, то будет failed = 0
Подключаемся в UI под login/password - admin/positive и запрашиваем лицензию
    https://{df.iloc[32]['node1']}
Grafana доступна по ссылке ниже, login/password - admin/admin
    https://{df.iloc[32]['node1']}:3000
""",
    "en": f"""
Manual installation commands can be found in the file {filename}.txt

For automated installation:
    1. Assign IP addresses on the cluster interfaces of the nodes, for example:
       ifconfig <interface_name> up; ip a add <IP>/<netmask> dev <interface_name>
    2. Copy the inventory.yaml and playbook.yaml files to the first base node
    3. Activate the virtual environment:
       source /opt/ptaf/pywsc/bin/activate
    4. Verify that all nodes are reachable via cluster interfaces:
       ansible all -i ./inventory.yaml -m ping
    5. Run Ansible:
       If you have bonds or you need to keep your wsc settings run 
       ansible-playbook -i inventory.yaml playbook.yaml --skip-tags rmwsc

       Default run: 
       ansible-playbook -i inventory.yaml playbook.yaml
    6. If Ansible fails at the config commit stage, you can retry:
       ansible-playbook -i inventory.yaml playbook.yaml --start-at-task "Commit configuration changes"
    7. Deactivate the virtual environment:
       deactivate
    8. Done!

Then run infrastructure, monitoring, and deployment:
    /var/pt/infra/current/install.sh
    /var/pt/infra/current/install.sh --action=add_monitoring
    /var/pt/ptaf-deploy/current/install.sh

If the installation completes successfully, failed = 0

Log in to the UI using login/password: admin/positive and request a license:
    https://{df.iloc[32]['node1']}

Grafana is available at the link below (login/password: admin/admin):
    https://{df.iloc[32]['node1']}:3000
"""
}

    readme = README[LANG]


    with open('readme.txt', 'w', encoding='utf-8') as file:
        file.write(readme)
    print()
    print(t("manual_commands_hint", file=filename + ".txt"))
    print(t("auto_install_hint", file="readme.txt"))
    # for x in cmd:
    #     print(x)


if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(t("error_occurred"), e)
        print("\n" + t("traceback"))
        traceback.print_exc()  # Выводит полную трассировку
    finally:
        input(t("press_enter"))
    
