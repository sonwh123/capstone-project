"""
THIP DB export (data/ours/raw/, original table/column names) -> pipeline-ready CSVs (data/ours/processed/).

  python prepare_our_data.py [raw_dir] [out_dir] [--channels saved_books,rooms,feeds,likes,saved_feeds] [--drop-status inactive]

Does what the generic pipeline cannot: soft-delete filtering, FEED-only comments,
splitting nullable FK columns (posts.book_id / posts.room_id) into edge files,
exploding books.author_name ('^'-separated), and building user_book.csv =
earliest interaction per (user, book) over the chosen channels (label for
our_data_union_config.json).
"""
import argparse
import os
import sys

import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument('raw_dir', nargs='?', default='data/ours/raw')
ap.add_argument('out_dir', nargs='?', default='data/ours/processed')
ap.add_argument('--channels', default='saved_books,rooms,feeds,likes,saved_feeds')
ap.add_argument('--drop-status', default='inactive')  # 'expired' rooms/users are history, not deletions
args = ap.parse_args()
drop = {s.strip().lower() for s in args.drop_status.split(',') if s.strip()}
os.makedirs(args.out_dir, exist_ok=True)


def read(table, cols):
    df = pd.read_csv(os.path.join(args.raw_dir, table + '.csv'), dtype=str)  # str keeps ids exact (no 12.0)
    missing = [c for c in cols if c not in df.columns]
    if missing:
        sys.exit(f'{table}.csv: missing columns {missing}')
    for c in df.columns:
        if c.endswith('_id'):  # '12.0' (float export of a nullable column) must equal '12'
            df[c] = df[c].str.replace(r'\.0$', '', regex=True)
    if 'status' in df.columns:
        print(f'{table}.status', df['status'].value_counts(dropna=False).to_dict())
        df = df[~df['status'].str.lower().isin(drop)]
    return df


def write(name, df):
    df.to_csv(os.path.join(args.out_dir, name), index=False)
    print(f'{name}: {len(df)} rows')


users = read('users', ['user_id', 'alias'])
write('users.csv', users[['user_id', 'alias']].dropna())

followings = read('followings', ['user_id', 'following_user_id', 'created_at'])
write('followings.csv', followings[['user_id', 'following_user_id', 'created_at']])

books = read('books', ['book_id', 'author_name', 'publisher'])
authors = books[['book_id', 'author_name']].dropna().assign(author=lambda d: d.author_name.str.split('^')).explode('author')
authors['author'] = authors['author'].str.strip()
write('book_author.csv', authors[authors.author != ''][['book_id', 'author']].drop_duplicates())
pubs = books[['book_id', 'publisher']].dropna().assign(publisher=lambda d: d.publisher.str.strip())
write('book_publisher.csv', pubs[pubs.publisher != ''].drop_duplicates())

rooms = read('rooms', ['room_id', 'book_id', 'created_at'])
write('room_book.csv', rooms[['room_id', 'book_id']].dropna())

rp = read('room_participants', ['room_id', 'user_id', 'created_at'])
pct = pd.to_numeric(rp['user_percentage'], errors='coerce') if 'user_percentage' in rp.columns else pd.Series(float('nan'), index=rp.index)
# shortcut: progress/100 floored at 0.1 so 0% members keep an edge, unknown = 1.0; tune the floor if GA favours it
rp['progress'] = (pct / 100).clip(0.1, 1).fillna(1.0)
write('room_participants.csv', rp[['room_id', 'user_id', 'created_at', 'progress']])

posts = read('posts', ['post_id', 'user_id', 'book_id', 'room_id', 'created_at'])
write('posts.csv', posts[['post_id', 'user_id', 'created_at']])
write('post_book.csv', posts[['post_id', 'book_id']].dropna())
write('post_room.csv', posts[['post_id', 'room_id']].dropna())

comments = read('comments', ['comment_id', 'post_id', 'user_id', 'post_type', 'created_at'])
write('comments.csv', comments[comments.post_type.str.upper() == 'FEED'][['comment_id', 'post_id', 'user_id', 'created_at']])

post_likes = read('post_likes', ['user_id', 'post_id', 'created_at'])
write('post_likes.csv', post_likes[['user_id', 'post_id', 'created_at']])
saved_books = read('saved_books', ['user_id', 'book_id', 'created_at'])
write('saved_books.csv', saved_books[['user_id', 'book_id', 'created_at']])
saved_feeds = read('saved_feeds', ['user_id', 'post_id', 'created_at'])
write('saved_feeds.csv', saved_feeds[['user_id', 'post_id', 'created_at']])

# user -> book interactions from every channel, earliest event per pair
channel = {
    'saved_books': saved_books[['user_id', 'book_id', 'created_at']],
    'rooms': rp.merge(rooms[['room_id', 'book_id']].dropna(), on='room_id')[['user_id', 'book_id', 'created_at']],
    'feeds': posts[['user_id', 'book_id', 'created_at']].dropna(subset=['book_id']),
    'saved_feeds': saved_feeds.merge(posts[['post_id', 'book_id']].dropna(), on='post_id')[['user_id', 'book_id', 'created_at']],
    'likes': post_likes.merge(posts[['post_id', 'book_id']].dropna(), on='post_id')[['user_id', 'book_id', 'created_at']],
}
chosen = [c.strip() for c in args.channels.split(',')]
unknown = [c for c in chosen if c not in channel]
if unknown:
    sys.exit(f'unknown channel {unknown}; choose from {list(channel)}')
ub = pd.concat([channel[c] for c in chosen]).dropna().sort_values('created_at').drop_duplicates(['user_id', 'book_id'])
write('user_book.csv', ub[['book_id', 'user_id', 'created_at']])

per_user = ub.groupby('user_id').size()
print(f'user_book users: >=1 {(per_user >= 1).sum()} | >=2 (test label) {(per_user >= 2).sum()} | >=3 (val label) {(per_user >= 3).sum()}')
