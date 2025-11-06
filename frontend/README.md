# ServiceNow AI Assistant - Frontend

React + Vite frontend for the ServiceNow AI Assistant.

## Tech Stack

- **React 18** - UI framework
- **Vite** - Build tool and dev server
- **TailwindCSS** - Styling
- **React Router** - Routing
- **Axios** - HTTP client
- **Lucide React** - Icons

## Development

```bash
# Install dependencies
npm install

# Start dev server
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

## Project Structure

```
src/
├── components/
│   └── Layout.jsx          # Main layout with navigation
├── pages/
│   ├── Dashboard.jsx       # Incidents dashboard
│   ├── IncidentAnalysis.jsx # Incident details & AI chat
│   └── UploadSOP.jsx       # SOP upload page
├── App.jsx                 # Main app with routing
├── main.jsx                # Entry point
└── index.css               # Global styles & Tailwind
```

## Features

### Dashboard
- View all ServiceNow incidents
- Group by assignment group
- Statistics cards
- Click to analyze incidents

### Incident Analysis
- Detailed incident view
- Search related incidents
- Find KB articles
- AI chat assistant
- Real-time responses

### Upload SOP
- Drag & drop file upload
- Support for PDF, DOCX, TXT
- Category and tags
- View uploaded documents

## API Integration

The frontend connects to the Flask backend at `http://localhost:5000`.

Endpoints used:
- `GET /api/incidents` - Fetch incidents
- `GET /api/incidents/:id` - Get incident details
- `GET /api/incidents/:id/related` - Related incidents
- `GET /api/incidents/:id/kb-articles` - KB articles
- `POST /api/chat` - AI chat
- `POST /api/upload-sop` - Upload documents
- `GET /api/sop-files` - List uploaded files

## Customization

### Colors
Edit `tailwind.config.js` to change the color scheme.

### Styling
Global styles are in `src/index.css`. Component styles use Tailwind utility classes.

### Layout
Modify `src/components/Layout.jsx` to change navigation or header.

## Building for Production

```bash
npm run build
```

This creates an optimized build in the `dist/` directory.

To serve the production build:
```bash
npm run preview
```

Or deploy the `dist/` folder to any static hosting service.
