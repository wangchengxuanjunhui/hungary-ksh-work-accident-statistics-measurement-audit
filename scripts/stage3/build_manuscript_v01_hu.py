# -*- coding: utf-8 -*-
"""Build Manuscript_draft_v0.1.md for round-027 Hungary from the citation-key template.

Numbers references in order of first appearance and writes the Vancouver reference list.
Outputs a mapping JSON for verification.
"""
import json
import re
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\_src\round027_hungary\stage3")
STAGE3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-匈牙利工作事故统计测量审计")
TEMPLATE = SRC / "manuscript_v01_hu_template.md"
OUT = STAGE3 / "Manuscript_draft_v0.1.md"

REFS = {
    "ksh42": "Hungarian Central Statistical Office (KSH). STADAT table 4.1.1.45: work accidents, home accidents and fires, Hungary, 1990-2025 (ege0042). Budapest: KSH. Available from: https://www.ksh.hu/stadat_files/ege/hu/ege0042.html (accessed 29 December 2026).",
    "ksh43": "Hungarian Central Statistical Office (KSH). STADAT table 4.1.1.46: number of work accidents by national economy branch, Hungary, 2010-2025 (ege0043), Hungarian and English versions. Budapest: KSH. Available from: https://www.ksh.hu/stadat_files/ege/en/ege0043.html (accessed 29 December 2026).",
    "ksh_yearbook": "Hungarian Central Statistical Office (KSH). Hungarian Statistical Yearbook 2025, chapter 3.4, table 3.4.28. Budapest: KSH. Available from: https://www.ksh.hu/evkonyvek/2025/magyar-statisztikai-evkonyv-2025/pdf/statevk2025_3_4.pdf (accessed 29 December 2026).",
    "ksh_meth": "Hungarian Central Statistical Office (KSH). Health, accidents methodology: methodological change from reference year 2025 (Hungarian and English pages). Budapest: KSH. Available from: https://www.ksh.hu/docs/eng/modsz/ege_meth.html (accessed 29 December 2026).",
    "ksh_adac": "Hungarian Central Statistical Office (KSH). Metadata page ADAC: accidents. Budapest: KSH. Available from: https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=110&p_ot_id=100&p_obj_id=ADAC (accessed 29 December 2026).",
    "ksh_0581": "Hungarian Central Statistical Office (KSH). Metadata page 0581: TE\u00c1OR'08 classification. Budapest: KSH. Available from: https://www.ksh.hu/apps/meta.objektum?p_lang=HU&p_menu_id=310&p_ot_id=300&p_obj_id=0581 (accessed 29 December 2026).",
    "eurostat": "Eurostat. Accidents at work statistics: non-fatal accidents at work by NACE Rev. 2 activity and sex (hsw_n2_01), fatal accidents at work by NACE Rev. 2 activity (hsw_n2_02), accidents at work by days lost and NACE Rev. 2 activity (hsw_n2_04), Hungary, 2008-2024. Dissemination API, updated 21 October 2026 and 25 September 2026. Available from: https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/hsw_n2_01?geo=HU&format=JSON&lang=EN (accessed 29 December 2026).",
    "merisalu": "Merisalu E, Lepp\u00e4l\u00e4 J, Jakob MC, et al. Variation in Eurostat and national statistics of accidents in agriculture. Agron Res. 2019;17(5):1969-1983. doi:10.15159/ar.19.190",
    "ivascu": "Ivascu LV, Cioca LI. Occupational accidents assessment by field of activity and investigation model for prevention and control. Safety. 2019;5(1):12. doi:10.3390/safety5010012",
    "yalcin": "YAL\u00c7IN E. Socioeconomic determinants of occupational accidents in OECD countries. Rev Cercet Interv Soc. 2026;94:7-25. doi:10.33788/rcis.94.1",
    "tompa": "Tompa E, Mofidi A, van den Heuvel S, et al. Economic burden of work injuries and diseases: a framework and application in five European Union countries. BMC Public Health. 2021;21(1):49. doi:10.1186/s12889-020-10050-7",
    "mudenha": "Mudenha WF, Naicker N, Singh T. Impact of the macro-environment on the reporting of occupational injuries and illnesses by low-income workers compared to middle-income workers in South Africa: a mixed-methods study protocol. BMJ Open. 2022;12(8):e063384. doi:10.1136/bmjopen-2022-063384",
    "rezaeidarzi2024": "Rezaei Darzi E, Berecki-Gisolf J. Assessing the quality of emergency department data for injury surveillance in Victoria, Australia: a comparative analysis of two Victorian hospital data sources. BMJ Open. 2024;14(6):e084621. doi:10.1136/bmjopen-2024-084621",
    "rezaeidarzi2022": "Rezaei Darzi E, Berecki-Gisolf J, Fernando DT. How representative is the Victorian Emergency Minimum Dataset (VEMD) for population-based injury surveillance in Victoria? A retrospective observational study of administrative healthcare data. BMJ Open. 2022;12(12):e063115. doi:10.1136/bmjopen-2022-063115",
    "cruzausejo": "Cruz-Ausejo L, Cama-Ttito NA, Flores Solano P, et al. Occupational accidents in mining workers: scoping review of studies published in the last 13 years. BMJ Open. 2024;14(10):e080572. doi:10.1136/bmjopen-2023-080572",
    "sagaro": "Sagaro GG, Di Canio M, Battineni G, et al. Incidence of occupational injuries and diseases among seafarers: a descriptive epidemiological study based on contacts from onboard ships to the Italian Telemedical Maritime Assistance Service in Rome, Italy. BMJ Open. 2021;11(3):e044633. doi:10.1136/bmjopen-2020-044633",
    "cockburn": "European Agency for Safety and Health at Work. A review of methods used across Europe to estimate work-related accidents and illnesses among the self-employed. Luxembourg: Publications Office of the European Union; 2010. doi:10.2802/39479",
    "strobe": "von Elm E, Altman DG, Egger M, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X",
}

KEY_RE = re.compile(r"\[([a-z0-9_]+(?:\s*;\s*[a-z0-9_]+)*)\]")


def main():
    text = TEMPLATE.read_text(encoding="utf-8")
    order = []
    for m in KEY_RE.finditer(text):
        keys = [k.strip() for k in m.group(1).split(";")]
        for k in keys:
            if k not in REFS:
                raise SystemExit("unknown citation key: %s" % k)
            if k not in order:
                order.append(k)

    num = {k: i + 1 for i, k in enumerate(order)}

    def repl(m):
        keys = [k.strip() for k in m.group(1).split(";")]
        nums = sorted(num[k] for k in keys)
        return "[" + ",".join(str(n) for n in nums) + "]"

    body = KEY_RE.sub(repl, text)
    ref_lines = []
    for k in order:
        ref_lines.append("%d. %s" % (num[k], REFS[k]))
    body = body.replace("@@REFERENCES@@", "\n".join(ref_lines))
    OUT.write_text(body, encoding="utf-8", newline="\n")

    mapping = {
        "generated_at": "2026-12-29",
        "output": str(OUT),
        "n_references": len(order),
        "order": [{"number": num[k], "key": k, "reference": REFS[k]} for k in order],
        "cited_keys": order,
        "uncited_defined_keys": [k for k in REFS if k not in order],
    }
    (SRC / "manuscript_v01_reference_mapping.json").write_text(
        json.dumps(mapping, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("wrote", OUT, "chars", len(body), "refs", len(order))
    print("order:", [(num[k], k) for k in order])


if __name__ == "__main__":
    main()
