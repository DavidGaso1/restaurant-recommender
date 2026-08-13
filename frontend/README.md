# Restaurant Recommendation Frontend

Modern React-based frontend for the Restaurant AI Recommendation System.

## Features

- **Personalized Recommendations**: AI-powered restaurant suggestions based on preferences
- **Real-time Trending**: Discover trending restaurants in your area
- **Food Analysis**: Analyze nutritional information and health impact of food items
- **Search & Discovery**: Comprehensive search with filtering capabilities
- **User Dashboard**: Personalized recommendations and interaction tracking
- **Responsive Design**: Mobile-first UI with TailwindCSS
- **Dark Mode Ready**: Easy theme switching

## Tech Stack

- **React 18**: UI library
- **Vite 5**: Fast build tool and dev server
- **React Router v6**: Client-side routing
- **Axios**: HTTP client
- **Zustand**: State management
- **TailwindCSS**: Utility-first CSS framework
- **Lucide React**: Icon library

## Installation

```bash
cd frontend
npm install
```

## Development

Start the development server:

```bash
npm run dev
```

The frontend will be available at `http://localhost:3000` and automatically proxies API calls to `http://localhost:8000`.

## Build

Create an optimized production build:

```bash
npm run build
```

Preview the production build:

```bash
npm run preview
```

## Project Structure

```
frontend/
├── src/
│   ├── api.js                 # API client with Axios
│   ├── store.js              # Zustand stores (auth, recommendations, restaurants)
│   ├── index.css             # TailwindCSS styles
│   ├── main.jsx              # React entry point
│   ├── App.jsx               # Main app component with routing
│   ├── components/
│   │   ├── Layout.jsx        # Nav, footer, outlet
│   │   ├── RestaurantCard.jsx    # Restaurant display card
│   │   └── FoodAnalyzer.jsx      # Food analysis component
│   └── pages/
│       ├── Home.jsx          # Landing page with trending
│       ├── Search.jsx        # Search with filters
│       ├── RestaurantDetail.jsx  # Detail page + similar items
│       ├── Dashboard.jsx     # Personalized recommendations
│       └── Profile.jsx       # User profile management
├── index.html                # HTML template
├── vite.config.js            # Vite configuration
├── tailwind.config.js        # TailwindCSS config
├── postcss.config.js         # PostCSS config
├── .env.development          # Dev API URL
└── .env.production           # Prod API URL
```

## API Integration

The frontend integrates with the REST API via `src/api.js`:

- **Health checks**: `GET /api/health`
- **Recommendations**: `POST /api/recommendations`
- **Trending**: `GET /api/trending`
- **Search**: `GET /api/items/search?q=...`
- **Similar Items**: `GET /api/similar/{id}`
- **Food Analysis**: `POST /api/analyze/food`
- **User Management**: `GET/POST /api/users`
- **Interactions**: `POST /api/interactions`

## Environment Variables

### Development (`.env.development`)
```
VITE_API_URL=http://localhost:8000/api
```

### Production (`.env.production`)
```
VITE_API_URL=https://api.restaurantai.com/api
```

## State Management

Using Zustand for lightweight state management:

- **useAuthStore**: User authentication and profile
- **useRecommendationStore**: Recommendations and trending data
- **useRestaurantStore**: Restaurant data and filtering

## Styling

TailwindCSS is configured with custom utilities:

- `.btn`, `.btn-primary`, `.btn-secondary`: Button styles
- `.card`: Card component styles
- `.badge`, `.badge-success`, `.badge-primary`: Badge styles
- Custom color scheme: Primary red (restaurant theme)

## Performance Optimizations

- Lazy loading with React Router
- Lazy-loaded images and route-level code splitting
- Axios request/response interceptors
- Local storage for auth tokens
- CSS purging for production build

## Deployment

### Vercel
```bash
npm install -g vercel
vercel
```

### Netlify
```bash
npm install -g netlify-cli
netlify deploy --prod --dir=dist
```

### Docker
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
EXPOSE 3000
CMD ["npm", "run", "preview"]
```

## Contributing

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Submit a pull request

## License

MIT
