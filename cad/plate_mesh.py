"""Read a Prusa project containing separate named parts, one instance per object."""

from xml.etree import ElementTree as ET
from zipfile import ZipFile

import numpy as np


def read_parts(path):
    with ZipFile(path) as project:
        model = ET.fromstring(project.read("3D/3dmodel.model"))
        config = ET.fromstring(project.read("Metadata/Slic3r_PE_model.config"))
    assert model.get("unit") == "millimeter"
    for item in model.findall("{*}build/{*}item"):
        idx = item.get("objectid")
        obj = model.find(f"{{*}}resources/{{*}}object[@id='{idx}']")
        matrix = np.fromstring(item.get("transform"), sep=" ").reshape(4, 3)
        vertices = np.array(
            [[float(v.get(k)) for k in "xyz"] for v in obj.iterfind(".//{*}vertex")]
        )
        vertices = vertices @ matrix[:3] + matrix[3]
        faces = np.array(
            [
                [int(f.get(k)) for k in ("v1", "v2", "v3")]
                for f in obj.iterfind(".//{*}triangle")
            ]
        )
        for vol in config.findall(f"object[@id='{idx}']/volume"):
            name = vol.find("metadata[@key='name']").get("value")
            subset = faces[int(vol.get("firstid")) : int(vol.get("lastid")) + 1]
            start, end = subset.min(), subset.max() + 1
            yield name, vertices[start:end], subset - start
