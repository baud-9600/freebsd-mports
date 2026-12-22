PORTNAME=	searchbase-crawl-worker
DISTVERSION=	1.5.7
CATEGORIES=	www

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Playwright fetch worker for Searchbase
WWW=		https://github.com/coolapso/searchbase

LICENSE=	AGPLv3
LICENSE_FILE=	${FILESDIR}/LICENSE

# www/chromium and www/py-playwright are installed separately; pulling them in
# here would rebuild Chromium and the whole Playwright Linux dependency set.
RUN_DEPENDS=	${PYTHON_PKGNAMEPREFIX}html2text>=0:textproc/py-html2text

USES=		python
USE_RC_SUBR=	searchbase_crawl_worker
NO_ARCH=	yes
NO_BUILD=	yes
DISTFILES=	# none
EXTRACT_ONLY=	# none

SUB_LIST=	PYTHON_CMD=${PYTHON_CMD}

WORKER_HOMEDIR=	/var/db/searchbase-crawl-worker

do-install:
	@${MKDIR} ${STAGEDIR}${PREFIX}/share/searchbase-crawl-worker
	${INSTALL_SCRIPT} ${FILESDIR}/worker.py \
		${STAGEDIR}${PREFIX}/share/searchbase-crawl-worker/worker.py
	@${MKDIR} ${STAGEDIR}${WORKER_HOMEDIR}

.include <bsd.port.mk>
