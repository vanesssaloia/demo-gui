# SPDX-FileCopyrightText: Vanessa Aloia
# SPDX-License-Identifier: MIT

"""Assets for data reader gui: paths of the toolbar icons."""

from importlib import resources

icons = resources.files(__package__).joinpath("icons")

ICONS = {
    "browse_file_icon": str(icons.joinpath("browse_file_icon.png")),
    "clear_icon": str(icons.joinpath("clear_icon.png")),
    "roi_selection_icon": str(icons.joinpath("roi_selection_icon.png")),
}
