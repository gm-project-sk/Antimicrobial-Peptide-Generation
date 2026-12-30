"""Step 00 CSV schema. Column names map to paths inside the original JSON."""

import json
import re
from typing import NamedTuple


class Table(NamedTuple):
    name: str
    index: str
    columns: dict


PEPTIDE = {
    "id": "id", "name": "name", "major_name": "majorName",
    "sequence_original": "sequence", "sequence_length": "sequenceLength",
    "complexity": "complexity.name", "synthesis_type": "synthesisType.name",
    "n_terminus": "nTerminus.name", "c_terminus": "cTerminus.name",
    "note_reference": "noteReference", "url": "url",
}
FLAGS = {
    "has_unusual_residues": "unusualAminoAcids",
    "has_intrachain_bonds": "intrachainBonds",
    "has_interchain_bonds": "interchainBonds",
    "has_coordination_bonds": "coordinationBonds",
    "has_pdb": "pdbs", "has_md_model": "structureModel",
}
ASSAY = {
    "activity_id": "id", "peptide_id": "peptideId",
    "measure_group": "activityMeasureGroup.name", "measure_value": "activityMeasureValue",
    "concentration_raw": "concentration", "unit_raw": "unit.name",
    "reference": "reference", "note": "note",
}
TARGET = {
    **ASSAY, "target_original": "targetSpecies.name",
    "target_description": "targetSpecies.description", "medium": "medium.name",
    "cfu": "cfu", "cfu_group": "cfuGroup.name",
}
CONDITIONS = {
    "activity_raw": "activity", "pH": "ph", "ionic_strength": "ionicStrength",
    "salt_condition": "saltType",
}
BOND = {
    "bond_id": "id", "bond_type": "type.name",
    "chain_participating": "chainParticipating.name", "bond_note": "note",
}
LABEL = {"name": "name", "description": "description"}
STRUCTURE = Table("structures", "structure_index", {
    "name": "name", "pdb_url": "pdbUrl", "pdb_file_url": "pdbFileUrl",
    "opm_url": "opmUrl", "protocol_id": "protocolId",
    "protocol_description": "protocolDescription",
    "representative_structure": "representativeStructure",
    "secondary_structure": "secondaryStructure", "self_consistency": "selfConsistency",
    "trajectory_dcd": "trajectoryDCD", "trajectory_psf": "trajectoryPSF",
    "trajectory_with_water_dcd": "trajectoryWithWaterDCD",
    "trajectory_with_water_psf": "trajectoryWithWaterPSF",
})
STRUCTURE_TYPES = {"pdbs": "PDB", "opms": "OPM", "structureModel": "DBAASP_model"}
STRUCTURE_EXTRA = ("structure_type", "pdb_id", "pdb_candidates_json", "local_path", "file_available")

# Each array element stays on its own row, in its original order. A complex's
# nested monomers are snapshots, never extra peptide or measurement rows.
TABLES = {
    "targetActivities": Table("target_activities", "activity_index", {**TARGET, **CONDITIONS}),
    "hemoliticCytotoxicActivities": Table("hemolytic_cytotoxic_activities", "activity_index", {
        **ASSAY, **CONDITIONS, "target_cell": "targetCell.name",
        "measure_group": "activityMeasureForLysisGroup.name",
        "measure_value": "activityMeasureForLysisValue",
    }),
    "intrachainBonds": Table("intrachain_bonds", "bond_index", {
        **BOND, "cycle_type": "cycleType.name", "position_1": "position1", "position_2": "position2",
    }),
    "interchainBonds": Table("interchain_bonds", "bond_index", {
        **BOND, "chain_1": "chain1", "chain_2": "chain2", "chain_3": "chain3",
        "chain_4": "chain4", "participating_in_cycle": "participatingInCycle",
    }),
    "coordinationBonds": Table("coordination_bonds", "bond_index", {
        "bond_id": "id", "peptide_id": "peptideId", "bond_number": "bondNumber",
        "group": "group", "metal_ions": "metalIons", "position": "positionOfAa",
        "reference": "reference",
    }),
    "unusualAminoAcids": Table("unusual_amino_acids", "modification_index", {
        "modification_id": "id", "position": "position", "before_modification": "beforeModification",
        "modification_type": "modificationType.name", "description": "modificationType.description",
        "note": "note",
    }),
    "monomers": Table("peptide_components", "component_index", {
        "component_dbaasp_id": "dbaaspId", "component_id": "id", "component_name": "name",
        "component_sequence": "sequence",
    }),
    "physicoChemicalProperties": Table("physicochemical_properties", "property_index", {
        "property_name": "name", "property_value": "value",
    }),
    "pdbs": STRUCTURE, "opms": STRUCTURE, "structureModel": STRUCTURE,
    "smiles": Table("smiles", "smiles_index", {
        "smiles_id": "id", "smiles": "smiles", "description": "description",
        "manually_edited": "manuallyEdited", "last_updated_at": "lastUpdatedAt",
        "pubchem_cid": "pubChemCid", "pubchem_url": "pubChemCidUrl", "image_url": "smilesImageUrl",
    }),
    "articles": Table("articles", "article_index", {
        "article_id": "id", "title": "title", "year": "year", "journal": "journal.name",
        "volume": "volume", "pages": "pages", "pubmed_id": "pubmed.pubmedId",
        "pubmed_url": "pubmed.pubmedUrl", "additional": "additional",
    }),
    "antibiofilmActivities": Table("antibiofilm_activities", "activity_index", TARGET),
    "synergies": Table("synergies", "synergy_index", {
        "synergy_id": "id", "peptide_id": "peptideId", "target_original": "targetSpecie.name",
        "measure_group": "activityMeasureGroup.name", "unit_raw": "unit.name",
        "antibiotic_id": "antibioticId", "antibiotic_name": "antibioticName",
        "antibiotic_activity": "antibioticActivity", "peptide_activity": "peptideActivity",
        "peptide_antibiotic_activity": "peptideAntibioticActivity",
        "antibiotic_peptide_activity": "antibioticPeptideActivity",
        "fici": "fici", "reference": "reference",
    }),
    "sourceGenes": Table("source_genes", "gene_index", {
        "gene_id": "id", "gene": "gene", "source": "source", "kingdom": "kingdom.name",
        "subkingdom": "subkingdom", "chromosome_location": "chromLoc", "locus": "locus",
        "plasmid": "plasmid", "note": "note",
    }),
    "targetGroups": Table("target_groups", "group_index", LABEL),
    "targetObjects": Table("target_objects", "object_index", LABEL),
    "uniprots": Table("uniprots", "uniprot_index", {
        "id": "id", "uniprot_id": "uniprotId", "url": "uniprotUrl",
        "description": "description", "pro_peptide": "proPeptide.name",
    }),
}


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def headers():
    result = {"peptides": ["dbaasp_id", *PEPTIDE, "has_lowercase_residues", *FLAGS,
                           "source_file", "metadata_json"]}
    for table in TABLES.values():
        extra = STRUCTURE_EXTRA if table is STRUCTURE else ()
        result[table.name] = ["dbaasp_id", table.index, *extra, *table.columns, "metadata_json"]
    return result


def project(item, columns):
    """Expose useful scalar columns while preserving exact source types and nested data."""
    remaining = item.copy()
    row = {}
    for column, path in columns.items():
        key, _, label = path.partition(".")
        value = item.get(key)
        if label:
            if isinstance(value, dict):
                value = value.get(label)
        elif isinstance(value, str) and value:
            # Only a direct, nonempty string survives CSV round trips unchanged.
            remaining.pop(key)
        row[column] = compact(value) if isinstance(value, (dict, list)) else value
    row["metadata_json"] = compact(remaining)
    return row


def restore(row, columns):
    """Undo project(), preserving empty strings, nulls, absent keys and numbers."""
    item = json.loads(row["metadata_json"])
    for column, path in columns.items():
        if "." not in path and row[column] and path not in item:
            item[path] = row[column]
    return item


def structure_fields(source, item, available, warn):
    fields = dict.fromkeys(STRUCTURE_EXTRA, "")
    fields["structure_type"] = STRUCTURE_TYPES[source]
    if source != "pdbs":
        return fields

    # Names can carry suffixes such as 8AN9_2. Keep conflicting references
    # visible and never infer a local structure from a ligand or model name.
    candidates = set()
    for key in ("name", "pdbUrl", "pdbFileUrl"):
        match = re.search(r"(?:^|/structure/(?:unreleased/)?|structureId=|/view/)([0-9][A-Za-z0-9]{3})(?:\b|_)",
                          item.get(key) or "", re.IGNORECASE)
        if match:
            candidates.add(match.group(1).upper())
    fields["pdb_candidates_json"] = compact(sorted(candidates))
    if len(candidates) != 1:
        warn("conflicting_pdb_ids" if candidates else "unresolved_pdb_id")
        return fields
    code = candidates.pop()
    fields.update(pdb_id=code, file_available=code in available)
    if code in available:
        fields["local_path"] = available[code]
    else:
        warn("missing_cif")
    return fields
