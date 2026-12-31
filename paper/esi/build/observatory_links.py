"""Lay out the observatory artwork as two linked maps above two static charts."""
from io import BytesIO

from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt
from PIL import Image

SITE = "https://gabrielhuav.github.io/Seismic_Data_Geosciences/index.html?workspace=large"
MAPS = (
    (SITE + "&lang=en&theme=blue&mode=light", "Open the world map of ComCat earthquakes, 1980–2025."),
    (SITE + "&catalogue=scsn-gc2025&from=2019-07-04&to=2019-12-31&mmin=1.5&unknown=0"
            "&area=35.3,-118.1,36.3,-117.1&lang=en&theme=blue&mode=light",
     "Open the Ridgecrest map, 4 July to 31 December 2019, magnitude 1.5 and above."),
)


def put_panel(paragraph, panel, width, description, link=None):
    """Keep every source pixel. Give each Word drawing its own accessible name and optional URL."""
    data = BytesIO()
    panel.save(data, "PNG")
    run = paragraph.add_run()
    run.font.size = Pt(1)
    shape = run.add_picture(data, width=Mm(width))
    properties = shape._inline.docPr
    properties.set("descr", description)
    if link:
        url, tooltip = link
        rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
        click = OxmlElement("a:hlinkClick")
        click.set(qn("r:id"), rid)
        click.set("tooltip", tooltip)
        properties.append(click)


def map_figure(top, bottom, path, width, description):
    """The gutter and horizontal break belong to the master made by observatory_figure.py."""
    with Image.open(path) as art:
        if art.size != (4110, 5012):
            raise ValueError("Check the observatory panel boundaries after changing the artwork")
        middle, cut = art.width // 2, 2863
        if any(extreme != (255, 255) for box in [(middle-1, 0, middle+1, cut), (0, cut-1, art.width, cut+1)]
               for extreme in art.crop(box).getextrema()):
            raise ValueError("A panel boundary in the observatory figure crosses printed content")
        top.paragraph_format.space_after = Pt(0)
        bottom.paragraph_format.space_before = Pt(0)
        descriptions = ("Epicentres follow the plate boundaries.",
                        "Epicentres form a band from north-west to south-east.")
        for i, entry in enumerate(MAPS):
            put_panel(top, art.crop((i*middle, 0, (i+1)*middle, cut)), width/2, entry[1] + " " + descriptions[i], entry)
        put_panel(bottom, art.crop((0, cut, art.width, art.height)), width, description)
