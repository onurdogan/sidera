import marimo

__generated_with = "0.17.6"
app = marimo.App(width="medium")


@app.cell
def _():
    from pathlib import Path
    import gzip
    import marimo as mo
    import shutil
    import subprocess
    return Path, gzip, mo, shutil, subprocess


@app.cell
def _(mo):
    mo.md(r"""
    # 🔥 Inferno

    *"Lasciate ogne speranza, voi ch'intrate..."*

    Welcome to the Inferno workflow.

    ---

    ## 🔥 Canto 05: Quality Filtering

    Primer-trimmed FASTQ files are quality filtered using VSEARCH.
    """)
    return


@app.cell
def _(mo):
    mo.md(r"""
    Enter desired primer-trimmed FASTQ folder path
    """)
    return


@app.cell
def define_primer_trimming_input(mo):
    # 📂 Quality Filtering Input Folder

    mo.md(
        """
    # 📂 Quality Filtering Input Folder

    ## **Enter desired primer-trimmed FASTQ folder path**

    Provide the directory containing primer-trimmed FASTQ files for quality filtering.
    """
    )

    input_dir = mo.ui.text(
        value="",
        label="Primer-trimmed FASTQ folder"
    )

    input_dir
    return (input_dir,)


@app.cell
def _(input_dir):
    input_dir.value
    return


@app.cell
def _(mo):
    mo.md(r"""
    # 🔍 FASTQ File Selection

    ## **__Select primer-trimmed FASTQ files for quality filtering__**

    Detected FASTQ files from the selected input folder will appear below.

    Choose the reads that will enter the quality filtering stage using VSEARCH.
    """)
    return


@app.cell
def select_trimmed_fastq_files_for_quality_filtering(Path, input_dir, mo):
    # 🔍 Detect FASTQ files in selected input folder

    # Wait here until an existing folder is entered. The cells that need the
    # folder do not run before that.

    _input_text = input_dir.value.strip()

    mo.stop(
        not _input_text,
        mo.md("Enter your primer-trimmed FASTQ folder above to continue.")
    )


    QUALITY_FILTER_INPUT_DIR = Path(_input_text).expanduser().absolute()

    mo.stop(
        not QUALITY_FILTER_INPUT_DIR.is_dir(),
        mo.md(
            f"Folder not found: `{QUALITY_FILTER_INPUT_DIR}`. "
            "Check the path and enter it again."
        )
    )


    # Find FASTQ files

    fastq_files = sorted(
        QUALITY_FILTER_INPUT_DIR.glob("*.fastq.gz")
    )

    mo.stop(
        not fastq_files,
        mo.md(
            f"No `.fastq.gz` files found in `{QUALITY_FILTER_INPUT_DIR}`. "
            "Check that this is the folder with the trimmed reads."
        )
    )


    # File names

    fastq_names = [
        file.name
        for file in fastq_files
    ]


    # Multiselect FASTQ files

    fastq_selector = mo.ui.multiselect(
        options=fastq_names,
        label="Select primer-trimmed FASTQ files for quality filtering"
    )


    fastq_selector
    return QUALITY_FILTER_INPUT_DIR, fastq_selector


@app.cell
def _(fastq_selector, filtered_paths):
    # ✅ Verify input and output file counts match
    #
    # The number of selected FASTQ files should equal
    # the number of generated quality filtered output files.

    len(fastq_selector.value), len(filtered_paths)
    return


@app.cell
def define_quality_filtering_path(QUALITY_FILTER_INPUT_DIR, mo):
    # Define Inferno and quality filtering output paths

    INFERNO_DIR = (
        QUALITY_FILTER_INPUT_DIR
        .parents[0]
    )


    QUALITY_FILTERING_DIR = (
        INFERNO_DIR
        / "canto_05_quality_filtering"
    )


    mo.md(
        f"""
    ## Detected workflow paths

    Input folder:

    `{QUALITY_FILTER_INPUT_DIR}`


    Inferno folder:

    `{INFERNO_DIR}`


    Quality filtering output:

    `{QUALITY_FILTERING_DIR}`
    """
    )
    return (QUALITY_FILTERING_DIR,)


@app.cell
def _(fastq_selector):
    fastq_selector.value
    return


@app.cell
def _(mo):
    mo.md(r"""
    # ⚙️ Quality Filtering Settings

    The starting values are not right for every marker. Choose values for your own amplicon and read length.

    - **Maximum expected errors (maxEE):** the number of wrong bases expected in a read, calculated from its quality scores. Reads above the limit are discarded. Lower values are stricter. Longer reads collect more expected errors, so the same limit is stricter for them.
    - **Minimum and maximum length:** reads outside this range are discarded, not shortened. Limits that do not fit the length of your trimmed reads can remove most of them, including real species.

    **Example:** if every read was cut to 120 bp in Canto 04, setting both limits to 120 keeps only the full-length reads.
    """)
    return


@app.cell
def _(mo):
    # ⚙️ Quality filtering parameters for VSEARCH

    max_ee = mo.ui.number(
        value=1,
        start=0,
        step=1,
        label="Maximum expected errors (maxEE)"
    )


    min_length = mo.ui.number(
        value=110,
        start=0,
        step=1,
        label="Minimum sequence length"
    )


    max_length = mo.ui.number(
        value=160,
        start=0,
        step=1,
        label="Maximum sequence length"
    )


    mo.vstack(
        [
            max_ee,
            min_length,
            max_length
        ]
    )
    return max_ee, max_length, min_length


@app.cell
def _(max_ee, max_length, min_length, mo):
    # Prepare VSEARCH quality filtering parameters

    MAX_EE = max_ee.value
    MIN_LENGTH = min_length.value
    MAX_LENGTH = max_length.value


    settings_problems = []

    if MAX_EE is None or MIN_LENGTH is None or MAX_LENGTH is None:
        settings_problems.append("Enter a value for all three settings.")
    elif MIN_LENGTH > MAX_LENGTH:
        settings_problems.append(
            f"The minimum length ({MIN_LENGTH}) is greater than the maximum "
            f"length ({MAX_LENGTH}), so every read would be discarded."
        )


    mo.md(
        "## Check the settings\n\n"
        + "\n".join(f"- {problem}" for problem in settings_problems)
        if settings_problems
        else f"""
    ## VSEARCH quality filtering parameters

    Maximum expected errors (maxEE):

    `{MAX_EE}`


    Minimum sequence length:

    `{MIN_LENGTH} bp`


    Maximum sequence length:

    `{MAX_LENGTH} bp`
    """
    )
    return MAX_EE, MAX_LENGTH, MIN_LENGTH, settings_problems


@app.cell
def _(QUALITY_FILTERING_DIR, fastq_selector, mo):
    # Generate quality filtering output filenames

    def filtered_name(filename):
        sample = (
            filename
            .removesuffix(".fastq.gz")
            .removesuffix("_trimmed")
        )
        return f"{sample}_quality_filtered.fastq.gz"


    filtered_paths = [
        QUALITY_FILTERING_DIR / filtered_name(file)
        for file in fastq_selector.value
    ]


    mo.md(
        f"""
    ## Generated quality filtered files

    {chr(10).join(
        [f"- `{p.name}`" for p in filtered_paths]
    )}
    """
    )
    return (filtered_paths,)


@app.cell
def _(filtered_paths):
    filtered_paths
    return


@app.cell
def _(QUALITY_FILTERING_DIR):
    # 📂 Log directory for VSEARCH reports (created when filtering runs)

    VSEARCH_LOG_DIR = (
        QUALITY_FILTERING_DIR
        / "logs"
    )

    VSEARCH_LOG_DIR
    return (VSEARCH_LOG_DIR,)


@app.cell
def _(shutil):
    vsearch_path = shutil.which("vsearch")

    vsearch_path
    return (vsearch_path,)


@app.cell
def _(mo, subprocess, vsearch_path):
    mo.stop(
        vsearch_path is None,
        mo.md(
            "VSEARCH was not found. Install it, or start marimo from the "
            "environment where it is installed."
        )
    )

    test = subprocess.run(
        [
            vsearch_path,
            "--version"
        ],
        capture_output=True,
        text=True
    )

    test.stdout, test.stderr
    return


@app.cell
def define_quality_filtering_run(mo):
    # ▶️ Filtering starts only when the button is pressed

    overwrite_outputs = mo.ui.checkbox(
        value=False,
        label="Replace quality filtered files that already exist"
    )


    run_filtering = mo.ui.run_button(
        label="Run quality filtering"
    )


    mo.vstack(
        [
            overwrite_outputs,
            run_filtering
        ]
    )
    return overwrite_outputs, run_filtering


@app.cell
def run_quality_filtering(
    MAX_EE,
    MAX_LENGTH,
    MIN_LENGTH,
    QUALITY_FILTER_INPUT_DIR,
    VSEARCH_LOG_DIR,
    fastq_selector,
    filtered_paths,
    gzip,
    mo,
    overwrite_outputs,
    run_filtering,
    settings_problems,
    shutil,
    subprocess,
    vsearch_path,
):
    mo.stop(
        not run_filtering.value,
        mo.md("Press **Run quality filtering** to start.")
    )

    mo.stop(
        vsearch_path is None,
        mo.md("Nothing was run. VSEARCH was not found.")
    )

    mo.stop(
        bool(settings_problems),
        mo.md("Nothing was run. Correct the settings listed above first.")
    )

    mo.stop(
        not filtered_paths,
        mo.md("Nothing was run. Select at least one FASTQ file first.")
    )

    mo.stop(
        len(set(filtered_paths)) < len(filtered_paths),
        mo.md(
            "Nothing was run. Two selected files would get the same output "
            "name. Select only one of them."
        )
    )


    # Create the output and log folders only now that filtering really starts

    VSEARCH_LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    quality_filter_results = []

    for input_file, output_file in zip(
        fastq_selector.value,
        filtered_paths
    ):

        input_fastq = (
            QUALITY_FILTER_INPUT_DIR / input_file
        )

        log_file = (
            VSEARCH_LOG_DIR
            / f"{input_file.replace('.fastq.gz','')}_quality_filtering.log"
        )

        # Keep existing filtered files unless the user chose to replace them

        if output_file.exists() and not overwrite_outputs.value:
            quality_filter_results.append(
                {
                    "sample": input_file,
                    "output": str(output_file),
                    "status": "skipped: output already exists",
                    "log": str(log_file)
                }
            )
            continue


        # VSEARCH writes plain text, so its output is compressed afterwards.
        # Both steps use temporary files, so that a failed run neither leaves
        # an incomplete filtered file nor damages an earlier one.

        partial_fastq = output_file.with_name(
            f".partial_{output_file.name.removesuffix('.gz')}"
        )
        partial_gz = output_file.with_name(f".partial_{output_file.name}")

        try:
            result = subprocess.run(
                [
                    vsearch_path,
                    "--fastq_filter",
                    str(input_fastq),
                    "--fastq_maxee",
                    str(MAX_EE),
                    "--fastq_minlen",
                    str(MIN_LENGTH),
                    "--fastq_maxlen",
                    str(MAX_LENGTH),
                    "--fastqout",
                    str(partial_fastq)
                ],
                capture_output=True,
                text=True
            )

            with open(log_file, "w") as f:
                f.write(result.stdout)
                f.write(result.stderr)

            if result.returncode == 0:
                with (
                    open(partial_fastq, "rb") as plain,
                    gzip.open(partial_gz, "wb", compresslevel=6) as packed
                ):
                    shutil.copyfileobj(plain, packed)

                partial_gz.replace(output_file)
        finally:
            partial_fastq.unlink(missing_ok=True)
            partial_gz.unlink(missing_ok=True)

        quality_filter_results.append(
            {
                "sample": input_file,
                "output": str(output_file),
                "status": (
                    "filtered"
                    if result.returncode == 0
                    else f"failed (code {result.returncode}): see log"
                ),
                "log": str(log_file)
            }
        )

    quality_filter_results
    return (quality_filter_results,)


@app.cell
def summarize_vsearch_results(Path, quality_filter_results):
    # ✅ Verify quality filtered FASTQ output files

    # Create an empty list that will store output file information
    filtered_check = [

        {
            # Get only the filename from the full path
            "file": p.name,

            # Check whether the quality filtered FASTQ file exists
            "exists": p.exists(),

            # Get file size in bytes, convert to MB, and round to 2 decimals
            "size_MB": (
                round(p.stat().st_size / 1024**2, 2)
                if p.exists()
                else None
            )
        }

        # Repeat the dictionary creation for every output of this run
        for p in (Path(r["output"]) for r in quality_filter_results)
    ]


    # Display the final verification table/list
    filtered_check
    return


@app.cell
def _(Path, quality_filter_results):
    # ============================================================
    # Summarize VSEARCH quality filtering performance
    # ============================================================

    import re
    import pandas as pd


    def summarize_quality_filtering(log_results):

        quality_filter_summary = []

        for filtering_result in log_results:

            # The log of a skipped sample may come from other settings, so
            # its counts are not shown

            log_text = (
                Path(filtering_result["log"]).read_text()
                if filtering_result["status"] == "filtered"
                else ""
            )

            kept_match = re.search(
                r"(\d+)\s+sequences kept",
                log_text
            )

            discarded_match = re.search(
                r"(\d+)\s+sequences discarded",
                log_text
            )

            kept_reads = (
                int(kept_match.group(1))
                if kept_match
                else None
            )

            discarded_reads = (
                int(discarded_match.group(1))
                if discarded_match
                else None
            )

            total_reads = (
                kept_reads + discarded_reads
                if kept_reads is not None and discarded_reads is not None
                else None
            )

            quality_filter_summary.append(
                {
                    "sample": filtering_result["sample"],
                    "status": filtering_result["status"],
                    "total_reads": total_reads,
                    "quality_filtered_reads": kept_reads,
                    "discarded_reads": discarded_reads,
                    "retained_percent": (
                        round(
                            kept_reads / total_reads * 100,
                            2
                        )
                        if total_reads
                        else None
                    )
                }
            )

        return pd.DataFrame(
            quality_filter_summary
        )


    quality_filter_summary = summarize_quality_filtering(
        quality_filter_results
    )

    quality_filter_summary
    return


if __name__ == "__main__":
    app.run()
