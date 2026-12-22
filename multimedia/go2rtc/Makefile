PORTNAME=	go2rtc
DISTVERSION=	1.9.14
CATEGORIES=	multimedia
USE_GITHUB=	AlexxIT
GH_PROJECT=	go2rtc

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Real-time streaming server that converts media to RTSP, WebRTC, MSE, HLS, MP4
WWW=		https://github.com/AlexxIT/go2rtc

LICENSE=	AGPLv3

USES=		go:1.24
GO_BUILD=	github.com/AlexxIT/go2rtc

do-install:
	${INSTALL_PROGRAM} ${WRKDIR}/${PORTNAME} ${STAGEDIR}${PREFIX}/bin/${PORTNAME}

.include <bsd.port.mk>
