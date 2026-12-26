# The official PostgreSQL, without two things that it doesn't need and that are never patched in between.
FROM postgres:17-trixie
# gosu only changes the user at the start. It is made with an old version of Go. Debian's setpriv does the same.
# In another folder on the path, because a scan still finds a program that was only written over.
COPY --chmod=755 gosu /usr/local/sbin/gosu
# A certificate key for examples, which is the same for everybody who has this image. Nothing uses it.
RUN rm -f /usr/local/bin/gosu /etc/ssl/private/ssl-cert-snakeoil.key /etc/ssl/certs/ssl-cert-snakeoil.pem \
 && gosu postgres id
