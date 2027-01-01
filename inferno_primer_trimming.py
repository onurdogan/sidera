import marimo

__generated_with = "0.17.6"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path
    import marimo as mo
    import subprocess
    return Path, mo, subprocess


@app.cell
def _(mo):
    mo.md(r"""
    # 🔥 Inferno

    *"Lasciate ogne speranza, voi ch'intrate..."*

    Welcome to the Inferno workflow.

    Here, raw sequencing reads enter the fire of processing and emerge as refined datasets ready for downstream analysis.

    ---

    ## 🔥 Canto II-III-IV: Primer Trimming for Single-End

    Before entering the next stages of the pipeline, FASTQ files are prepared through primer trimming using **cutadapt**.

    ### 🔥 Workflow Path

    canto_II_single_end
            ↓
    canto_IV_primer_trimming
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    # 📂 FASTQ Input Folder

    ## **__Enter FASTQ input folder path__**

    Provide the directory containing FASTQ files for primer trimming.
    """)
    return


@app.cell
def define_primer_trimming_input(mo):
    # 📂 Define input folder containing FASTQ files for primer trimming

    input_path = mo.ui.text(
        value="",
        label="Enter FASTQ input folder path"
    )

    input_path
    return (input_path,)


@app.cell
def _(input_path):
    input_path.value
    return


@app.cell
def _(mo):
    mo.md(r"""
    # 🔍 FASTQ File Selection

    ## **__Select FASTQ files for primer trimming__**

    Detected FASTQ files from the selected input folder will appear below.

    Choose the reads that will enter the primer trimming stage.
    """)
    return


@app.cell
def select_fastq_files_for_trimming(Path, input_path, mo):
    # 🔍 Detect FASTQ files in selected input folder

    # Wait here until an existing folder is entered. The cells that need the
    # folder do not run before that.

    _input_text = input_path.value.strip()

    mo.stop(
        not _input_text,
        mo.md("Enter your FASTQ input folder above to continue.")
    )


    TRIMMING_INPUT_DIR = Path(_input_text).expanduser().absolute()

    mo.stop(
        not TRIMMING_INPUT_DIR.is_dir(),
        mo.md(
            f"Folder not found: `{TRIMMING_INPUT_DIR}`. "
            "Check the path and enter it again."
        )
    )


    # Find FASTQ files

    fastq_files = sorted(
        [
            *TRIMMING_INPUT_DIR.glob("*.fastq.gz"),
            *TRIMMING_INPUT_DIR.glob("*.fastq")
        ]
    )


    # File names

    fastq_names = [
        file.name
        for file in fastq_files
    ]


    # Multiselect FASTQ files

    fastq_selector = mo.ui.multiselect(
        options=fastq_names,
        label="Select FASTQ files for primer trimming"
    )


    fastq_selector
    return TRIMMING_INPUT_DIR, fastq_selector


@app.cell
def define_primer_trimming_paths(TRIMMING_INPUT_DIR, mo):
    # Define Inferno and primer trimming output paths

    INFERNO_DIR = (
        TRIMMING_INPUT_DIR
        .parents[0]
    )


    PRIMER_TRIMMING_DIR = (
        INFERNO_DIR
        / "canto_04_primer_trimming"
    )


    mo.md(
        f"""
    ## Detected workflow paths

    Input folder:

    `{TRIMMING_INPUT_DIR}`


    Inferno folder:

    `{INFERNO_DIR}`


    Primer trimming output:

    `{PRIMER_TRIMMING_DIR}`
    """
    )
    return (PRIMER_TRIMMING_DIR,)


@app.cell
def _(fastq_selector):
    fastq_selector.value
    return


@app.cell
def define_primer_sequences(mo):
    # 🧬 Enter primer sequences for cutadapt

    p5_primer = mo.ui.text(
        value="",
        label="Primer at the start of the read (P5, 5' → 3')"
    )


    p7_primer = mo.ui.text(
        value="",
        label="Primer at the end of the read (P7, as it appears in the read; can be empty)"
    )


    anchoring = mo.ui.dropdown(
        options=[
            "TRUE",
            "FALSE"
        ],
        value="FALSE",
        label="Anchoring: P5 primer must be at the very start of the read"
    )


    mo.vstack(
        [
            p5_primer,
            p7_primer,
            anchoring
        ]
    )
    return anchoring, p5_primer, p7_primer


@app.cell
def _(anchoring, mo, p5_primer, p7_primer):
    # Check current widget values

    mo.md(
        f"""
    P5 value:

    `{p5_primer.value}`


    P7 value:

    `{p7_primer.value}`


    Anchoring:

    `{anchoring.value}`
    """
    )
    return


@app.cell
def _(mo):
    mo.md(r"""
    # ⚙️ Trimming Settings

    The starting values do not discard or shorten any reads. Choose values for your own marker, primers and read length.

    - **Primer at the end of the read (P7):** leave this empty if your reads are too short to reach the second primer. If they do reach it, enter the **reverse complement** of the reverse primer, because that is how it appears in the read.
    - **Maximum error rate:** the share of primer bases that may differ. At 0.10 a 26 bp primer may have 2 errors, at 0.15 it may have 3. Higher values keep more reads, but also accept less certain primer matches.
    - **Discard reads without the primer:** such reads are often off-target or low quality. Leave this off if the primers were already removed, because every read would be discarded.
    - **Cut reads to length:** cuts the end of longer reads after the primer is removed. Shorter reads are not changed.
    - **Minimum length:** discards reads that are shorter than this after trimming.

    **Example:** COI reads of 150 bp with a 26 bp primer at the start have about 124 bp left after trimming. Cutting to 120 and setting the minimum length to 120 gives reads of equal length.
    """)
    return


@app.cell
def define_trimming_settings(mo):
    # ⚙️ Cutadapt settings (0 means "off" for the two length settings)

    error_rate = mo.ui.number(
        value=0.1,
        start=0,
        stop=0.5,
        step=0.01,
        label="Maximum error rate"
    )


    discard_untrimmed = mo.ui.checkbox(
        value=False,
        label="Discard reads without the primer"
    )


    cut_length = mo.ui.number(
        value=0,
        start=0,
        step=1,
        label="Cut reads to length (bp, 0 = off)"
    )


    trimmed_min_length = mo.ui.number(
        value=0,
        start=0,
        step=1,
        label="Minimum length after trimming (bp, 0 = off)"
    )


    mo.vstack(
        [
            error_rate,
            discard_untrimmed,
            cut_length,
            trimmed_min_length
        ]
    )
    return cut_length, discard_untrimmed, error_rate, trimmed_min_length


@app.cell
def _():
    def build_cutadapt_options(
        p5,
        p7,
        anchored,
        max_error_rate,
        discard_without_primer,
        cut_to,
        min_length
    ):
        """Return (cutadapt options, list of problems with the settings)."""

        p5 = "".join(p5.split()).upper()
        p7 = "".join(p7.split()).upper()

        problems = []

        for name, primer in (("P5", p5), ("P7", p7)):
            unknown = sorted(set(primer) - set("ACGTURYSWKMBDHVNI"))
            if unknown:
                problems.append(
                    f"The {name} primer contains characters that are not "
                    f"DNA bases: {' '.join(unknown)}"
                )

        if not p5 and not p7:
            problems.append("Enter at least one primer.")

        if anchored and p7 and not p5:
            problems.append(
                "Anchoring applies to the P5 primer, but no P5 primer is entered."
            )

        if cut_to and min_length > cut_to:
            problems.append(
                f"The minimum length ({min_length}) is greater than the cut "
                f"length ({cut_to}), so every read would be discarded."
            )

        if problems:
            return [], problems


        # Without anchoring, cutadapt accepts a match of only 3 bases at the
        # start of the read. When reads without the primer are discarded, ask
        # for the full primer, so that chance matches do not count as primers.

        if anchored:
            front = f"^{p5}"
        elif discard_without_primer:
            front = f"{p5};min_overlap={len(p5)}"
        else:
            front = p5


        # Cutadapt removes only one primer per read when -g and -a are given
        # separately. A linked pair (P5...P7) removes both. P5 is required,
        # P7 is removed only in reads that reach it.

        if p5 and p7:
            options = ["-a", f"{front};required...{p7};optional"]
        elif p5:
            options = ["-g", front]
        else:
            options = ["-a", p7]


        options += ["-e", str(max_error_rate)]

        if discard_without_primer:
            options.append("--discard-untrimmed")

        if cut_to:
            options += ["--length", str(cut_to)]

        if min_length:
            options += ["--minimum-length", str(min_length)]

        return options, problems
    return (build_cutadapt_options,)


@app.cell
def _(
    anchoring,
    build_cutadapt_options,
    cut_length,
    discard_untrimmed,
    error_rate,
    mo,
    p5_primer,
    p7_primer,
    trimmed_min_length,
):
    # Prepare cutadapt options from the settings above

    import shlex

    cutadapt_options, settings_problems = build_cutadapt_options(
        p5=p5_primer.value,
        p7=p7_primer.value,
        anchored=anchoring.value == "TRUE",
        max_error_rate=error_rate.value or 0,
        discard_without_primer=discard_untrimmed.value,
        cut_to=int(cut_length.value or 0),
        min_length=int(trimmed_min_length.value or 0)
    )


    mo.md(
        "## Check the settings\n\n"
        + "\n".join(f"- {problem}" for problem in settings_problems)
        if settings_problems
        else "## Cutadapt command\n\n"
        f"`cutadapt {shlex.join(cutadapt_options)} -o OUTPUT INPUT`"
    )
    return cutadapt_options, settings_problems


@app.cell
def _(PRIMER_TRIMMING_DIR, fastq_selector, mo):
    # Generate primer trimming output filenames
    #
    # Output is always compressed, also for plain .fastq input, because
    # Canto 05 only looks for .fastq.gz files.

    def trimmed_name(filename):
        sample = (
            filename
            .removesuffix(".gz")
            .removesuffix(".fastq")
            .removesuffix("_SE")
        )
        return f"{sample}_trimmed.fastq.gz"


    trimmed_paths = [
        PRIMER_TRIMMING_DIR / trimmed_name(file)
        for file in fastq_selector.value
    ]


    mo.md(
        f"""
    ## Generated trimmed files

    {chr(10).join(
        [f"- `{p.name}`" for p in trimmed_paths]
    )}
    """
    )
    return (trimmed_paths,)


@app.cell
def _(trimmed_paths):
    trimmed_paths
    return


@app.cell
def _(PRIMER_TRIMMING_DIR):
    # 📂 Log directory for cutadapt reports (created when trimming runs)

    CUTADAPT_LOG_DIR = (
        PRIMER_TRIMMING_DIR
        / "logs"
    )

    CUTADAPT_LOG_DIR
    return (CUTADAPT_LOG_DIR,)


@app.cell
def _():
    import shutil

    shutil.which("cutadapt")
    return


@app.cell
def _(subprocess):
    test = subprocess.run(
        [
            "cutadapt",
            "--version"
        ],
        capture_output=True,
        text=True
    )

    test.stdout, test.stderr
    return


@app.cell
def define_trimming_run(mo):
    # ▶️ Trimming starts only when the button is pressed

    overwrite_outputs = mo.ui.checkbox(
        value=False,
        label="Replace trimmed files that already exist"
    )


    run_trimming = mo.ui.run_button(
        label="Run primer trimming"
    )


    mo.vstack(
        [
            overwrite_outputs,
            run_trimming
        ]
    )
    return overwrite_outputs, run_trimming


@app.cell
def run_cutadapt_primer_trimming(
    CUTADAPT_LOG_DIR,
    TRIMMING_INPUT_DIR,
    cutadapt_options,
    fastq_selector,
    mo,
    overwrite_outputs,
    run_trimming,
    settings_problems,
    subprocess,
    trimmed_paths,
):
    mo.stop(
        not run_trimming.value,
        mo.md("Press **Run primer trimming** to start.")
    )

    mo.stop(
        bool(settings_problems),
        mo.md("Nothing was run. Correct the settings listed above first.")
    )

    mo.stop(
        not trimmed_paths,
        mo.md("Nothing was run. Select at least one FASTQ file first.")
    )

    mo.stop(
        len(set(trimmed_paths)) < len(trimmed_paths),
        mo.md(
            "Nothing was run. Two selected files would get the same output "
            "name. Select only one of them."
        )
    )


    # Create the output and log folders only now that trimming really starts

    CUTADAPT_LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    cutadapt_results = []

    for input_file, output_file in zip(
        fastq_selector.value,
        trimmed_paths
    ):

        input_fastq = (
            TRIMMING_INPUT_DIR / input_file
        )

        log_file = (
            CUTADAPT_LOG_DIR
            / f"{input_file.removesuffix('.gz').removesuffix('.fastq')}_cutadapt.log"
        )

        # Keep existing trimmed files unless the user chose to replace them

        if output_file.exists() and not overwrite_outputs.value:
            cutadapt_results.append(
                {
                    "sample": input_file,
                    "output": str(output_file),
                    "status": "skipped: output already exists",
                    "log": str(log_file)
                }
            )
            continue


        # Write to a temporary file first, so that a failed run neither leaves
        # an incomplete trimmed file nor damages an earlier one

        partial_file = output_file.with_name(f".partial_{output_file.name}")

        result = subprocess.run(
            [
                "cutadapt",
                *cutadapt_options,
                "-o",
                str(partial_file),
                str(input_fastq)
            ],
            capture_output=True,
            text=True
        )

        if result.returncode == 0:
            partial_file.replace(output_file)
        else:
            partial_file.unlink(missing_ok=True)

        with open(log_file, "w") as f:
            f.write(result.stdout)
            f.write(result.stderr)

        cutadapt_results.append(
            {
                "sample": input_file,
                "output": str(output_file),
                "status": (
                    "trimmed"
                    if result.returncode == 0
                    else f"failed (code {result.returncode}): see log"
                ),
                "log": str(log_file)
            }
        )

    cutadapt_results
    return (cutadapt_results,)


@app.cell
def summarize_cutadapt_results(Path, cutadapt_results):
    # ✅ Verify trimmed FASTQ output files

    # Create an empty list that will store output file information
    trimmed_check = [

        {
            # Get only the filename from the full path
            "file": p.name,

            # Check whether the trimmed FASTQ file exists
            "exists": p.exists(),

            # Get file size in bytes, convert to MB, and round to 2 decimals
            "size_MB": (
                round(p.stat().st_size / 1024**2, 2)
                if p.exists()
                else None
            )
        }

        # Repeat the dictionary creation for every output of this run
        for p in (Path(r["output"]) for r in cutadapt_results)
    ]


    # Display the final verification table/list
    trimmed_check
    return


@app.cell
def _(Path, cutadapt_results):
    # ============================================================
    # Summarize cutadapt primer trimming performance
    # ============================================================

    import re
    import pandas as pd


    def summarize_primer_trimming(log_results):

        # Read counts in the cutadapt report. A count is missing from the
        # report when its setting is off.

        report_lines = {
            "total_reads": r"Total reads processed:\s+([\d,]+)",
            "reads_with_primer": r"Reads with adapters:\s+([\d,]+)",
            "discarded_no_primer": r"Reads discarded as untrimmed:\s+([\d,]+)",
            "discarded_too_short": r"Reads that were too short:\s+([\d,]+)",
            "reads_written": r"Reads written \(passing filters\):\s+([\d,]+)"
        }

        summary_rows = []

        for trimming_result in log_results:

            row = {
                "sample": trimming_result["sample"],
                "status": trimming_result["status"]
            }

            # The log of a skipped sample may come from other settings, so
            # its counts are not shown

            log_text = (
                Path(trimming_result["log"]).read_text()
                if trimming_result["status"] == "trimmed"
                else ""
            )

            for column, pattern in report_lines.items():
                match = re.search(pattern, log_text)
                row[column] = (
                    int(match.group(1).replace(",", ""))
                    if match
                    else None
                )

            row["primer_percent"] = (
                round(row["reads_with_primer"] / row["total_reads"] * 100, 1)
                if row["total_reads"]
                else None
            )

            summary_rows.append(row)

        return pd.DataFrame(summary_rows)


    cutadapt_summary = summarize_primer_trimming(cutadapt_results)

    cutadapt_summary
    return (pd,)


@app.cell
def _(fastq_selector, trimmed_paths):
    len(fastq_selector.value), len(trimmed_paths)
    return


@app.cell
def _():
    return


if __name__ == "__main__":
    app.run()
