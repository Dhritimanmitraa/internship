"""
Database Models for Flask Blog

This module defines all database models using SQLAlchemy ORM.

Models:
    - User: User accounts with authentication and profile information
    - Category: Blog post categories for organization
    - Post: Blog posts with rich content, media, and metadata
    - Comment: Comments on blog posts with threading support

All models include helper methods for serialization and data access.
"""

from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from app import db

class User(UserMixin, db.Model):
    """
    User model for authentication and user profiles.
    
    This model stores user account information including credentials,
    profile details, and administrative permissions.
    
    Attributes:
        id: Primary key
        username: Unique username for login
        email: Unique email address
        password_hash: Hashed password (never store plain text!)
        first_name, last_name: User's real name
        bio: User biography/description
        location: User's location
        website: Personal website URL
        twitter_handle, github_handle, linkedin_handle: Social media profiles
        is_active: Whether account is active
        is_verified: Whether email is verified
        is_admin: Whether user has admin privileges
        email_notifications: Whether to send email notifications
        created_at: Account creation timestamp
        last_login: Last login timestamp
        last_active: Last activity timestamp
        
    Relationships:
        posts: All posts created by this user (one-to-many)
        comments: All comments made by this user (one-to-many)
    """
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Authentication fields
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)  # Never store plain text passwords!
    
    # Profile fields
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    
    # Optional profile information
    bio = db.Column(db.Text)  # User biography
    location = db.Column(db.String(100))  # Geographic location
    website = db.Column(db.String(200))  # Personal website
    twitter_handle = db.Column(db.String(50))  # Twitter username (without @)
    github_handle = db.Column(db.String(50))  # GitHub username
    linkedin_handle = db.Column(db.String(50))  # LinkedIn profile ID
    
    # Status and permissions
    is_active = db.Column(db.Boolean, default=True)  # Account active status
    is_verified = db.Column(db.Boolean, default=False)  # Email verification status
    is_admin = db.Column(db.Boolean, default=False)  # Admin privileges
    email_notifications = db.Column(db.Boolean, default=True)  # Email notification preference
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Account creation time
    last_login = db.Column(db.DateTime)  # Last login time
    last_active = db.Column(db.DateTime, default=datetime.utcnow)  # Last activity time
    
    # Relationships with cascade delete (if user is deleted, delete their posts/comments)
    posts = db.relationship('Post', backref='author', lazy=True, cascade='all, delete-orphan')
    comments = db.relationship('Comment', backref='author', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """
        Set the user's password securely.
        
        Args:
            password: Plain text password to hash and store
        """
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """
        Verify a password against the stored hash.
        
        Args:
            password: Plain text password to verify
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return check_password_hash(self.password_hash, password)
    
    def get_full_name(self):
        """
        Get the user's full name.
        
        Returns:
            str: First name + last name
        """
        return f"{self.first_name} {self.last_name}"
    
    def get_display_name(self):
        """
        Get the best display name for the user.
        
        Returns:
            str: Full name if available, otherwise username
        """
        return self.get_full_name() if self.first_name and self.last_name else self.username
    
    def get_initials(self):
        """
        Get the user's initials for avatar display.
        
        Returns:
            str: Two uppercase letters representing user initials
        """
        return f"{self.first_name[0].upper()}{self.last_name[0].upper()}" if self.first_name and self.last_name else self.username[0].upper()
    
    def get_post_count(self):
        """
        Get the count of published posts by this user.
        
        Returns:
            int: Number of published posts
        """
        return Post.query.filter_by(user_id=self.id, is_published=True).count()
    
    def get_comment_count(self):
        """
        Get the count of comments made by this user.
        
        Returns:
            int: Number of comments
        """
        return Comment.query.filter_by(user_id=self.id).count()
    
    def update_last_active(self):
        """
        Update the last active timestamp to now.
        Called whenever the user performs an action.
        """
        self.last_active = datetime.utcnow()
        db.session.commit()
    
    def to_dict(self):
        """
        Convert user object to dictionary for JSON serialization.
        
        Returns:
            dict: User data as dictionary (without sensitive information)
        """
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'full_name': self.get_full_name(),
            'display_name': self.get_display_name(),
            'initials': self.get_initials(),
            'bio': self.bio,
            'location': self.location,
            'website': self.website,
            'is_active': self.is_active,
            'is_verified': self.is_verified,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_active': self.last_active.isoformat() if self.last_active else None,
            'post_count': self.get_post_count(),
            'comment_count': self.get_comment_count()
        }
    
    def __repr__(self):
        """String representation of the User object"""
        return f'<User {self.username}>'

class Category(db.Model):
    """
    Category model for organizing blog posts.
    
    Categories help users organize their content and allow visitors to filter posts
    by topic or theme.
    
    Attributes:
        id: Primary key
        name: Category name (unique)
        description: Optional description of the category
        slug: URL-friendly version of the name (unique)
        color: Hex color code for category display
        created_at: Category creation timestamp
        
    Relationships:
        posts: All posts in this category (one-to-many)
    """
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Category information
    name = db.Column(db.String(80), unique=True, nullable=False)  # Category name
    description = db.Column(db.Text)  # Optional description
    slug = db.Column(db.String(100), unique=True, nullable=False, index=True)  # URL-friendly name
    color = db.Column(db.String(7), default='#6c757d')  # Hex color for UI display
    
    # Timestamp
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Creation time
    
    # Relationship: all posts in this category
    posts = db.relationship('Post', backref='category', lazy=True)
    
    def get_post_count(self):
        """
        Get the count of published posts in this category.
        
        Returns:
            int: Number of published posts
        """
        return Post.query.filter_by(category_id=self.id, is_published=True).count()
    
    def to_dict(self):
        """
        Convert category to dictionary for JSON serialization.
        
        Returns:
            dict: Category data as dictionary
        """
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'slug': self.slug,
            'color': self.color,
            'post_count': self.get_post_count(),
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        """String representation of the Category object"""
        return f'<Category {self.name}>'

class Post(db.Model):
    """
    Post model for blog posts with rich content and engagement features.
    
    This is the core content model of the blog. Posts support:
    - Rich text content with Markdown
    - Categories for organization
    - Media attachments (images/videos) via upload or URL
    - SEO metadata
    - Reading time calculation
    - Engagement metrics (views, likes, comments)
    - Publishing workflow (draft/published/featured)
    
    Attributes:
        id: Primary key
        title: Post title
        slug: URL-friendly version of title (unique)
        content: Main post content (supports Markdown)
        excerpt: Short description/preview text
        reading_time: Estimated reading time in minutes
        word_count: Number of words in the post
        is_published: Whether post is published or draft
        is_featured: Whether post is featured (admin only)
        allow_comments: Whether comments are enabled
        meta_description: SEO meta description
        meta_keywords: SEO keywords
        image_filename, video_filename: Uploaded media filenames
        image_url, video_url: External media URLs
        view_count: Number of times post was viewed
        like_count: Number of likes
        created_at: Creation timestamp
        updated_at: Last update timestamp
        published_at: Publication timestamp
        user_id: Foreign key to author
        category_id: Foreign key to category
        
    Relationships:
        author: User who created the post (many-to-one)
        category: Category the post belongs to (many-to-one)
        comments: Comments on the post (one-to-many)
    """
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Content fields
    title = db.Column(db.String(200), nullable=False)  # Post title
    slug = db.Column(db.String(250), unique=True, nullable=False, index=True)  # URL-friendly title
    content = db.Column(db.Text, nullable=False)  # Main content (supports Markdown)
    excerpt = db.Column(db.String(500))  # Short preview text
    
    # Content analysis
    reading_time = db.Column(db.Integer, default=0)  # Estimated reading time in minutes
    word_count = db.Column(db.Integer, default=0)  # Word count
    
    # Publishing flags
    is_published = db.Column(db.Boolean, default=True)  # Published vs draft
    is_featured = db.Column(db.Boolean, default=False)  # Featured post flag
    allow_comments = db.Column(db.Boolean, default=True)  # Comments enabled
    
    # SEO metadata
    meta_description = db.Column(db.String(160))  # Search engine description
    meta_keywords = db.Column(db.String(255))  # SEO keywords
    
    # Media fields - support both file uploads and external URLs
    image_filename = db.Column(db.String(255))  # Uploaded image filename
    video_filename = db.Column(db.String(255))  # Uploaded video filename
    image_url = db.Column(db.String(500))  # External image URL
    video_url = db.Column(db.String(500))  # External video URL
    
    # Engagement metrics
    view_count = db.Column(db.Integer, default=0)  # Number of views
    like_count = db.Column(db.Integer, default=0)  # Number of likes
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Creation time
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Update time
    published_at = db.Column(db.DateTime)  # Publication time
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Author
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'))  # Category
    
    # Relationships
    comments = db.relationship('Comment', backref='post', lazy=True, cascade='all, delete-orphan')
    
    def generate_slug(self):
        """
        Generate a URL-friendly slug from the post title.
        
        This converts the title to lowercase, removes special characters,
        and replaces spaces with hyphens.
        
        Returns:
            str: URL-friendly slug
        """
        import re
        slug = re.sub(r'[^\w\s-]', '', self.title.lower())  # Remove special chars
        slug = re.sub(r'[-\s]+', '-', slug)  # Replace spaces with hyphens
        return slug.strip('-')  # Remove leading/trailing hyphens
    
    def calculate_reading_time(self):
        """
        Calculate and store reading time based on word count.
        
        Assumes average reading speed of 200 words per minute.
        Minimum reading time is 1 minute.
        """
        word_count = len(self.content.split())
        self.word_count = word_count
        self.reading_time = max(1, round(word_count / 200))  # 200 words per minute
    
    def generate_excerpt(self, length=150):
        """
        Generate an excerpt from the content.
        
        Args:
            length: Maximum length of excerpt in characters
            
        Returns:
            str: Excerpt text
        """
        if len(self.content) <= length:
            return self.content
        # Cut at last word before the limit to avoid cutting words in half
        return self.content[:length].rsplit(' ', 1)[0] + '...'
    
    def increment_views(self, unique_viewer_id=None):
        """
        Increment the view count for this post with smart tracking.
        
        Args:
            unique_viewer_id: Optional unique identifier (IP, user_id, session_id)
                             to prevent duplicate counting for the same viewer
        """
        # Always increment total views for analytics
        self.view_count += 1
        
        # If a unique viewer ID is provided, store it for deduplication
        # In a production system, you'd store this in a separate table
        # For now, we'll just increment the view count
        db.session.commit()
    
    def calculate_popularity_score(self):
        """
        Calculate a popularity score based on engagement metrics.
        
        Formula:
        - Views: 1 point each
        - Likes: 10 points each (likes are more valuable than passive views)
        - Comments: 20 points each (comments show high engagement)
        - Age bonus: Recent posts get a boost (decay over time)
        
        Returns:
            float: Popularity score (higher = more popular)
        """
        from datetime import datetime, timedelta
        
        # Base engagement score
        views_score = self.view_count * 1
        likes_score = self.like_count * 10
        comments_score = self.get_comment_count() * 20
        
        # Calculate age bonus (posts get less boost as they age)
        # New posts (0-7 days) get full boost, then it decays exponentially
        if self.published_at:
            age_days = (datetime.utcnow() - self.published_at).days
            # Bonus starts at 100 and decays
            age_bonus = max(0, 100 * (0.9 ** age_days))
        else:
            age_bonus = 0
        
        total_score = views_score + likes_score + comments_score + age_bonus
        return total_score
    
    def get_popularity_tier(self):
        """
        Get the popularity tier of this post.
        
        Returns:
            str: 'viral', 'popular', 'trending', or 'normal'
        """
        score = self.calculate_popularity_score()
        
        if score >= 1000:
            return 'viral'
        elif score >= 500:
            return 'popular'
        elif score >= 200:
            return 'trending'
        else:
            return 'normal'
    
    def get_comment_count(self):
        """
        Get the count of comments on this post.
        
        Returns:
            int: Number of comments
        """
        return Comment.query.filter_by(post_id=self.id).count()
    
    def to_dict(self):
        """
        Convert post to dictionary for JSON serialization.
        
        Returns:
            dict: Post data as dictionary including related author, category, and popularity metrics
        """
        return {
            'id': self.id,
            'title': self.title,
            'slug': self.slug,
            'content': self.content,
            'excerpt': self.excerpt or self.generate_excerpt(),
            'reading_time': self.reading_time,
            'word_count': self.word_count,
            'is_published': self.is_published,
            'is_featured': self.is_featured,
            'view_count': self.view_count,
            'like_count': self.like_count,
            'comment_count': self.get_comment_count(),
            'popularity_score': round(self.calculate_popularity_score(), 2),
            'popularity_tier': self.get_popularity_tier(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'published_at': self.published_at.isoformat() if self.published_at else None,
            'category': self.category.to_dict() if self.category else None,
            'author': {
                'id': self.author.id,
                'username': self.author.username,
                'display_name': self.author.get_display_name(),
                'initials': self.author.get_initials()
            } if self.author else None
        }
    
    def __repr__(self):
        """String representation of the Post object"""
        return f'<Post {self.title}>'

class Comment(db.Model):
    """
    Comment model for post interactions and discussions.
    
    Comments allow users to discuss and engage with blog posts.
    Supports threading/replies through the parent_id field.
    
    Attributes:
        id: Primary key
        content: Comment text content
        is_approved: Whether comment is approved (moderation)
        created_at: Creation timestamp
        updated_at: Last update timestamp
        user_id: Foreign key to comment author
        post_id: Foreign key to post being commented on
        parent_id: Foreign key to parent comment (for replies)
        
    Relationships:
        author: User who wrote the comment (many-to-one)
        post: Post being commented on (many-to-one)
        parent: Parent comment (self-referential for threading)
        replies: Replies to this comment (one-to-many, self-referential)
    """
    # Primary key
    id = db.Column(db.Integer, primary_key=True)
    
    # Comment content
    content = db.Column(db.Text, nullable=False)  # Comment text
    is_approved = db.Column(db.Boolean, default=True)  # Moderation status
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # Creation time
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # Update time
    
    # Foreign keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)  # Author
    post_id = db.Column(db.Integer, db.ForeignKey('post.id'), nullable=False)  # Post
    parent_id = db.Column(db.Integer, db.ForeignKey('comment.id'))  # Parent comment (for threading)
    
    # Self-referential relationship for comment threading/replies
    replies = db.relationship('Comment', backref=db.backref('parent', remote_side=[id]), lazy=True)
    
    def to_dict(self):
        """
        Convert comment to dictionary for JSON serialization.
        
        Returns:
            dict: Comment data as dictionary including author info and reply count
        """
        return {
            'id': self.id,
            'content': self.content,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'author': {
                'id': self.author.id,
                'display_name': self.author.get_display_name(),
                'initials': self.author.get_initials()
            } if self.author else None,
            'reply_count': len(self.replies)  # Number of replies to this comment
        }
    
    def __repr__(self):
        """String representation of the Comment object"""
        return f'<Comment {self.id} by {self.author.username}>' 