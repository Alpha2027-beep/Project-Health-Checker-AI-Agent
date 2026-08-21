"""
renderer.py
Professional PowerPoint Renderer
"""

import os

from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.dml.color import RGBColor


class Renderer:

    def __init__(self, presentation, layout):

        self.prs = presentation
        self.layout = layout

        self.colors = {
            "primary": RGBColor(13, 71, 161),
            "navy": RGBColor(18, 34, 64),
            "green": RGBColor(46, 125, 50),
            "amber": RGBColor(249, 168, 37),
            "red": RGBColor(211, 47, 47),
            "gray": RGBColor(245, 247, 250),
            "light": RGBColor(235, 240, 246),
            "dark": RGBColor(34, 40, 49),
            "muted": RGBColor(98, 109, 128),
            "white": RGBColor(255, 255, 255)
        }

    def _write_block(self, text_frame, text, size, color, bold=False, align=PP_ALIGN.LEFT):

        text_frame.clear()
        text_frame.word_wrap = True

        lines = str(text).split("\n")

        for index, line in enumerate(lines):

            if index == 0:
                paragraph = text_frame.paragraphs[0]
            else:
                paragraph = text_frame.add_paragraph()

            paragraph.text = line
            paragraph.font.size = Pt(size)
            paragraph.font.bold = bold
            paragraph.font.color.rgb = self.colors[color]
            paragraph.alignment = align

    def draw_card(self, slide, cfg, fill="white", border="light"):

        shape = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(cfg["height"])
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = self.colors[fill]
        shape.line.color.rgb = self.colors[border]
        shape.line.width = Pt(1)
        return shape

    def draw_footer(self, slide, cfg, text):

        footer = slide.shapes.add_textbox(
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(cfg["height"])
        )
        self._write_block(footer.text_frame, text, 9, "muted")
        footer.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
        return footer

    def draw_chart(self, slide, cfg, image):

        if image is None or not os.path.exists(image):
            return

        frame = self.draw_card(slide, cfg, fill="white", border="light")
        frame.line.width = Pt(1)

        slide.shapes.add_picture(
            image,
            Inches(cfg["left"] + 0.06),
            Inches(cfg["top"] + 0.06),
            width=Inches(cfg["width"] - 0.12),
            height=Inches(cfg["height"] - 0.12)
        )

    def draw_kpi(self, slide, cfg, title, value, color="primary"):

        shape = self.draw_card(slide, cfg, fill=color, border=color)

        tf = shape.text_frame
        tf.clear()
        tf.margin_left = Inches(0.08)
        tf.margin_right = Inches(0.08)
        tf.margin_top = Inches(0.1)
        tf.margin_bottom = Inches(0.08)
        tf.word_wrap = True

        top = tf.paragraphs[0]
        top.text = title.upper()
        top.font.name = "Aptos"
        top.font.size = Pt(11)
        top.font.bold = True
        top.font.color.rgb = self.colors["white"]
        top.alignment = PP_ALIGN.CENTER

        value_para = tf.add_paragraph()
        value_para.text = str(value)
        value_para.font.name = "Aptos Display"
        value_para.font.size = Pt(28)
        value_para.font.bold = True
        value_para.font.color.rgb = self.colors["white"]
        value_para.alignment = PP_ALIGN.CENTER

    def draw_panel(self, slide, cfg, heading, body, border="light", accent="primary"):

        shape = self.draw_card(slide, cfg, fill="white", border=border)

        strip = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(0.12)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = self.colors[accent]
        strip.line.fill.background()

        tf = shape.text_frame
        tf.clear()
        tf.margin_left = Inches(0.16)
        tf.margin_right = Inches(0.12)
        tf.margin_top = Inches(0.16)
        tf.margin_bottom = Inches(0.08)
        tf.word_wrap = True

        header = tf.paragraphs[0]
        header.text = heading
        header.font.name = "Aptos Display"
        header.font.size = Pt(20)
        header.font.bold = True
        header.font.color.rgb = self.colors["navy"]

        for paragraph_text in str(body).split("\n"):
            paragraph = tf.add_paragraph()
            paragraph.text = paragraph_text
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(14)
            paragraph.font.color.rgb = self.colors["dark"]

        return shape

    def draw_recommendation_card(self, slide, cfg, title, items, color="primary"):

        shape = self.draw_card(slide, cfg, fill="white", border=color)

        strip = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(0.12)
        )
        strip.fill.solid()
        strip.fill.fore_color.rgb = self.colors[color]
        strip.line.fill.background()

        tf = shape.text_frame
        tf.clear()
        tf.margin_left = Inches(0.14)
        tf.margin_right = Inches(0.1)
        tf.margin_top = Inches(0.16)
        tf.margin_bottom = Inches(0.08)
        tf.word_wrap = True

        header = tf.paragraphs[0]
        header.text = title
        header.font.name = "Aptos Display"
        header.font.size = Pt(18)
        header.font.bold = True
        header.font.color.rgb = self.colors[color]

        for item in items:
            paragraph = tf.add_paragraph()
            paragraph.text = "• " + item
            paragraph.font.name = "Aptos"
            paragraph.font.size = Pt(13)
            paragraph.font.color.rgb = self.colors["dark"]

        return shape

    def draw_table(self, slide, cfg, dataframe):

        if dataframe is None or len(dataframe) == 0:
            return

        row_limit = cfg.get("row_limit", 10)
        rows = min(len(dataframe), row_limit) + 1
        columns = cfg["columns"]
        widths = cfg.get("column_widths", [])

        table = slide.shapes.add_table(
            rows,
            len(columns),
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(cfg["height"])
        ).table

        if widths:
            for index, width in enumerate(widths):
                if index < len(table.columns):
                    table.columns[index].width = Inches(width)

        for column_index, column_name in enumerate(columns):
            cell = table.cell(0, column_index)
            cell.text = column_name
            cell.fill.solid()
            cell.fill.fore_color.rgb = self.colors["navy"]
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.font.name = "Aptos"
            paragraph.font.bold = True
            paragraph.font.size = Pt(11)
            paragraph.font.color.rgb = self.colors["white"]
            paragraph.alignment = PP_ALIGN.CENTER

        for row_index, (_, row) in enumerate(dataframe.head(row_limit).iterrows(), start=1):
            for column_index, column_name in enumerate(columns):
                value = row.get(column_name, "")
                cell = table.cell(row_index, column_index)
                cell.text = "" if value is None else str(value)
                if row_index % 2 == 0:
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = RGBColor(247, 249, 252)
                paragraph = cell.text_frame.paragraphs[0]
                paragraph.font.name = "Aptos"
                paragraph.font.size = Pt(10)
                paragraph.font.color.rgb = self.colors["dark"]
                rag = str(row.get("_RAG", "")).upper()
                if column_name.upper() in {"RAG", "RISK", "STATUS"}:
                    if rag == "RED":
                        paragraph.font.color.rgb = self.colors["red"]
                    elif rag == "AMBER":
                        paragraph.font.color.rgb = self.colors["amber"]
                    elif rag == "GREEN":
                        paragraph.font.color.rgb = self.colors["green"]
                    paragraph.font.bold = True

        return table

    # ======================================================
    # Slide Decor
    # ======================================================

    def decorate_slide(self, slide, section=None, slide_no=None):

        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = self.colors["white"]

        width = self.prs.slide_width
        height = self.prs.slide_height

        top_band = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            0,
            0,
            width,
            Inches(0.28)
        )
        top_band.fill.solid()
        top_band.fill.fore_color.rgb = self.colors["navy"]
        top_band.line.fill.background()

        bottom_line = slide.shapes.add_shape(
            MSO_AUTO_SHAPE_TYPE.RECTANGLE,
            0,
            height - Inches(0.14),
            width,
            Inches(0.05)
        )
        bottom_line.fill.solid()
        bottom_line.fill.fore_color.rgb = self.colors["light"]
        bottom_line.line.fill.background()

        if section:
            tag = slide.shapes.add_shape(
                MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
                Inches(10.7),
                Inches(0.36),
                Inches(1.95),
                Inches(0.34)
            )
            tag.fill.solid()
            tag.fill.fore_color.rgb = self.colors["light"]
            tag.line.color.rgb = self.colors["light"]

            tf = tag.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            p.text = section.upper()
            p.font.size = Pt(10)
            p.font.bold = True
            p.font.color.rgb = self.colors["navy"]
            p.alignment = PP_ALIGN.CENTER

        if slide_no is not None:
            num = slide.shapes.add_textbox(
                Inches(12.35),
                Inches(6.88),
                Inches(0.35),
                Inches(0.16)
            )
            tf = num.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            p.text = str(slide_no)
            p.font.size = Pt(8)
            p.font.bold = True
            p.font.color.rgb = self.colors["muted"]
            p.alignment = PP_ALIGN.RIGHT

    # ======================================================
    # Generic textbox
    # ======================================================

    def textbox(
        self,
        slide,
        cfg,
        text,
        size=18,
        bold=False,
        color="dark",
        align=PP_ALIGN.LEFT
    ):

        box = slide.shapes.add_textbox(
            Inches(cfg["left"]),
            Inches(cfg["top"]),
            Inches(cfg["width"]),
            Inches(cfg["height"])
        )

        tf = box.text_frame
        tf.clear()

        p = tf.paragraphs[0]

        p.text = str(text)

        p.font.size = Pt(size)

        p.font.bold = bold

        p.font.color.rgb = self.colors[color]

        p.alignment = align

        tf.word_wrap = True

        return box

    # ======================================================
    # Generic Card
    # ======================================================

    def card(
        self,
        slide,
        cfg,
        fill="white",
        border="light"
    ):

        shape = slide.shapes.add_shape(

            MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,

            Inches(cfg["left"]),

            Inches(cfg["top"]),

            Inches(cfg["width"]),

            Inches(cfg["height"])

        )

        shape.fill.solid()

        shape.fill.fore_color.rgb = self.colors[fill]

        shape.line.color.rgb = self.colors[border]
        shape.line.width = Pt(1)

        return shape

    # ======================================================
    # Title
    # ======================================================

    def render_title(
        self,
        slide,
        cfg,
        text
    ):

        self.textbox(
            slide,
            cfg,
            text,
            size=34,
            bold=True,
            color="navy"
        )

    # ======================================================
    # Subtitle
    # ======================================================

    def render_subtitle(
        self,
        slide,
        cfg,
        text
    ):

        self.textbox(
            slide,
            cfg,
            text,
            size=18,
            color="muted"
        )

    # ======================================================
    # Body
    # ======================================================

    def render_body(
        self,
        slide,
        cfg,
        text
    ):

        self.textbox(
            slide,
            cfg,
            text,
            size=15,
            color="dark"
        )

    # ======================================================
    # Footer
    # ======================================================

    def render_footer(
        self,
        slide,
        cfg,
        text
    ):

        self.textbox(
            slide,
            cfg,
            text,
            size=9,
            color="muted"
        )

    def draw_card(self, slide, cfg, fill="white", border="light"):

        return self.card(slide, cfg, fill=fill, border=border)

    # ======================================================
    # KPI Card
    # ======================================================

    def render_kpi(
        self,
        slide,
        cfg,
        title,
        value,
        color="primary"
    ):
        self.draw_kpi(slide, cfg, title, value, color=color)

    # ======================================================
    # Executive Summary Card
    # ======================================================

    def render_summary_card(
        self,
        slide,
        cfg,
        title,
        body
    ):
        self.draw_panel(slide, cfg, title, body, border="light", accent="primary")

    # ======================================================
    # Chart
    # ======================================================

    def render_chart(
        self,
        slide,
        cfg,
        image
    ):
        self.draw_chart(slide, cfg, image)

    # ======================================================
    # Insight Panel
    # ======================================================

    def render_panel(
        self,
        slide,
        cfg,
        heading,
        body
    ):
        self.draw_panel(slide, cfg, heading, body)

            # ======================================================
    # Professional Risk Table
    # ======================================================

    def render_table(
        self,
        slide,
        cfg,
        dataframe
    ):

        if dataframe is None or len(dataframe) == 0:
            return

        return self.draw_table(slide, cfg, dataframe)

    # ======================================================
    # Recommendation Card
    # ======================================================

    def render_recommendation(
        self,
        slide,
        cfg,
        title,
        items,
        color="primary"
    ):
        return self.draw_recommendation_card(slide, cfg, title, items, color=color)

    # ======================================================
    # Project Summary Table
    # ======================================================

    def render_project_summary(
        self,
        slide,
        cfg,
        dataframe
    ):

        self.render_table(
            slide,
            cfg,
            dataframe
        )

    # ======================================================
    # Dispatcher
    # ======================================================

    def render(
        self,
        slide,
        element,
        data
    ):

        t = element["type"]

        if t == "title":

            self.render_title(
                slide,
                element,
                data.get("text", "")
            )

        elif t == "subtitle":

            self.render_subtitle(
                slide,
                element,
                data.get("text", "")
            )

        elif t == "body":

            self.render_body(
                slide,
                element,
                data.get("text", "")
            )

        elif t == "footer":

            self.render_footer(
                slide,
                element,
                data.get("text", "")
            )

        elif t == "kpi":

            self.render_kpi(
                slide,
                element,
                data["title"],
                data["value"],
                data.get("color", "primary")
            )

        elif t == "summary":

            self.render_summary_card(
                slide,
                element,
                data["title"],
                data["body"]
            )

        elif t == "image":

            self.render_chart(
                slide,
                element,
                data["path"]
            )

        elif t == "table":

            self.render_table(
                slide,
                element,
                data["data"]
            )

        elif t == "panel":

            self.render_panel(
                slide,
                element,
                data["title"],
                data["body"]
            )

        elif t == "recommendation":

            self.render_recommendation(
                slide,
                element,
                data["title"],
                data["items"],
                data.get("color", "primary")
            )