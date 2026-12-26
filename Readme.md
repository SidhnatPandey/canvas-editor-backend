# Suggestions API sample request

Use the following JSON as the request body for the Suggestions API:

```json
{
  "canvas": {
    "width": 600,
    "height": 350,
    "elements": [
      {
        "id": "title-1",
        "name": "headline",
        "type": "text",
        "x": 30,
        "y": 30,
        "width": 400,
        "height": 60,
        "rotation": 0,
        "opacity": 1,
        "visible": true,
        "locked": false,
        "content": "Build Your Future",
        "fontFamily": "Arial",
        "fontSize": 32,
        "fontWeight": "bold",
        "fontStyle": "normal",
        "textDecoration": "none",
        "textAlign": "left",
        "lineHeight": 1.2,
        "color": "#222222"
      },
      {
        "id": "subtitle-1",
        "name": "subtitle",
        "type": "text",
        "x": 30,
        "y": 110,
        "width": 350,
        "height": 45,
        "rotation": 0,
        "opacity": 1,
        "visible": true,
        "locked": false,
        "content": "Create something amazing today.",
        "fontFamily": "Arial",
        "fontSize": 18,
        "fontWeight": "normal",
        "fontStyle": "normal",
        "textDecoration": "none",
        "textAlign": "left",
        "lineHeight": 1.4,
        "color": "#555555"
      }
    ]
  },
  "instruction": "Create three professional and visually distinct designs."
}
```