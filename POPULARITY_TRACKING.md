# Popularity Tracking & Ranking System

## Overview

The blog now features an advanced popularity tracking and ranking system that ensures the most engaging content appears first. Posts are automatically sorted by their popularity score, which combines multiple engagement metrics.

## How It Works

### Popularity Score Calculation

The popularity score uses a weighted formula that values quality engagement over quantity:

```python
Score = (Views × 1) + (Likes × 10) + (Comments × 20) + Age_Bonus
```

**Scoring Breakdown:**
- **Views**: 1 point each (passive engagement)
- **Likes**: 10 points each (active approval)
- **Comments**: 20 points each (deep engagement)
- **Age Bonus**: Recent posts get a boost that decays over time
  - New posts (0-7 days): Full bonus (~100 points)
  - Exponential decay: Bonus reduces by 10% each day
  - Older posts lose the bonus after ~30 days

### Popularity Tiers

Posts are automatically categorized into tiers based on their score:

- **Viral**: Score ≥ 1000 points
- **Popular**: Score ≥ 500 points
- **Trending**: Score ≥ 200 points
- **Normal**: Score < 200 points

## Features

### 1. Smart View Tracking

- Tracks views with unique identifiers (IP address or user ID)
- Prevents duplicate counting for the same user
- Supports both authenticated and anonymous users

### 2. Multiple Sorting Options

Users can sort posts by:

- **Popularity** (default): Weighted score with age bonus
- **Date**: Most recent posts first
- **Likes**: Most liked posts first
- **Views**: Most viewed posts first

### 3. Related Posts Ranking

Related posts shown on individual post pages are sorted by popularity score, ensuring users see the most engaging related content.

### 4. Featured Posts Priority

Featured posts are sorted by popularity score within their featured category, ensuring the best content gets prominent placement.

## API Enhancements

### Like Endpoint

The `/api/like_post/<id>` endpoint now returns comprehensive engagement metrics:

```json
{
  "likes": 42,
  "views": 150,
  "popularity_score": 762.5,
  "popularity_tier": "popular"
}
```

### Post Data

All post objects now include popularity metrics:

```json
{
  "id": 1,
  "title": "Example Post",
  "popularity_score": 762.5,
  "popularity_tier": "popular",
  "view_count": 150,
  "like_count": 42,
  "comment_count": 10
}
```

## Technical Implementation

### Database Models

The `Post` model now includes:

- `calculate_popularity_score()`: Computes weighted popularity score
- `get_popularity_tier()`: Returns tier category
- Enhanced `increment_views()`: Tracks views with unique identifiers
- Updated `to_dict()`: Includes popularity metrics in JSON output

### Routes

- **Index Route**: Defaults to popularity sorting with multiple sort options
- **View Post Route**: Tracks views with unique identifiers
- **Like Post Route**: Returns comprehensive engagement metrics

## Usage

### Sorting Posts

To change the sorting method, add the `sort` parameter to the URL:

```
/?sort=popularity   # Default - sorts by popularity score
/?sort=date         # Sort by most recent
/?sort=likes        # Sort by most likes
/?sort=views        # Sort by most views
```

### Displaying Popularity Information

In templates, you can access:

```jinja2
{{ post.popularity_score }}      # Numeric score
{{ post.popularity_tier }}       # Tier category (viral, popular, trending, normal)
{{ post.view_count }}            # Total views
{{ post.like_count }}            # Total likes
{{ post.get_comment_count() }}   # Total comments
```

## Future Enhancements

Potential improvements for production:

1. **Unique Like Tracking**: Prevent users from liking the same post multiple times
2. **Caching**: Cache popularity scores for better performance
3. **Trending Topics**: Track trending categories based on recent engagement
4. **User Engagement Tracking**: Track which users viewed/liked what posts
5. **Time-based Trending**: Separate sorting for "trending today/week/month"
6. **Click-through Rate**: Track engagement from post lists to full views

## Performance Considerations

The popularity sorting algorithm loads all posts into memory for scoring. For large datasets (>1000 posts), consider:

- Adding a `popularity_score` column to the database
- Calculating scores in background jobs
- Using database-level sorting with cached scores
- Implementing pagination limits

## Benefits

1. **Better User Experience**: Most engaging content appears first
2. **Fair Ranking**: New quality content can compete with older posts
3. **Engagement Tracking**: Authors can see how their content performs
4. **Discoverability**: High-quality posts rise to the top
5. **Dynamic Content**: Fresh content gets visibility boost

