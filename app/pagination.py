from math import ceil


class Pagination(object):
    def __init__(self, total_count, page, per_page=20):
        self.page = page
        self.per_page = per_page
        self.total_count = total_count

    @property
    def pages(self):
        return int(ceil(self.total_count / float(self.per_page)))

    @property
    def has_prev(self):
        return self.page > 1

    @property
    def has_next(self):
        return self.page < self.pages

    @property
    def is_valid(self):
        return self.page <= self.pages

    @property
    def offset(self):
        return (self.page - 1) * self.per_page

    @property
    def begin(self):
        return self.offset

    @property
    def end(self):
        return self.offset + self.per_page

    def reset(self):
        self.page = 1

    def to_dict(self):
        if not self.is_valid:
            self.reset()

        return dict(
            pages=self.pages,
            has_prev=self.has_prev,
            has_next=self.has_next,
            page_indicies=list(self.iter_pages())
        )

    def iter_pages(self, left_edge=2, left_current=2, right_current=5, right_edge=2):
        last = 0
        for num in range(1, self.pages + 1):
            if num <= left_edge or (
                    num > self.page - left_current - 1 and num < self.page + right_current) or num > self.pages - right_edge:
                if last + 1 != num:
                    yield None
                yield num
                last = num
