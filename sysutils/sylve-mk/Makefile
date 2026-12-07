PORTNAME=	sylve-mk
DISTVERSION=	0.3.1.20261207
CATEGORIES=	sysutils

MAINTAINER=	mk@asdfghasdfgh.de
COMMENT=	Lightweight GUI for managing bhyve, jails, ZFS, and networking (mk branch)
WWW=		https://sylve.io/

LICENSE=	BSD2CLAUSE
LICENSE_FILE=	${WRKSRC}/LICENSE

IGNORE_FreeBSD_14=	requires OpenZFS 2.3.0 or newer and nlsysevent(4)
ONLY_FOR_ARCHS=	aarch64 amd64

RUN_DEPENDS=	dnsmasq>0:dns/dnsmasq \
		qemu-img:emulators/qemu@tools \
		swtpm>0:sysutils/swtpm \
		virsh:devel/libvirt

.include <bsd.port.options.mk>
.if ${ARCH} == amd64
RUN_DEPENDS+=	bhyve-firmware>0:sysutils/bhyve-firmware
.elif ${ARCH} == aarch64
RUN_DEPENDS+=	u-boot-bhyve-arm64>0:sysutils/u-boot-bhyve-arm64
.endif

USES=		go:modules samba:run
USE_GITHUB=	yes
GH_ACCOUNT=	baud-9600
GH_PROJECT=	Sylve
GH_TAGNAME=	b92fed0

USE_RC_SUBR=	sylve
SUB_FILES=	pkg-message

# Keep the runtime paths of sysutils/sylve so the package drops in beside it.
ETCDIR=		${PREFIX}/etc/sylve

# tip carries the CSMWrap helper and the built frontend for the branch; the
# v0.3.1 release has only the frontend.
MASTER_SITES=	https://github.com/AlchemillaHQ/Sylve/releases/download/tip/:assets
DISTFILES=	CSMWrap.iso.gz:assets \
		CSMWrap-build-manifest.json:assets \
		sylve-web-assets.tar.gz:assets

# The CSMWrap helper is copied into the tree as-is; neither file is an archive.
EXTRACT_ONLY=	${DISTFILES:NCSMWrap*:C/:.*//}

GO_TARGET=	./cmd/sylve

GH_TUPLE=	\
		BurntSushi:toml:v1.5.0:burntsushi_toml/vendor/github.com/BurntSushi/toml \
		RoaringBitmap:roaring:v1.2.3:roaringbitmap_roaring/vendor/github.com/RoaringBitmap/roaring \
		alchemillahq:gzfs:c0bf3add0a07:alchemillahq_gzfs/vendor/github.com/alchemillahq/gzfs \
		alecthomas:atomic:v0.1.0-alpha2:alecthomas_atomic/vendor/github.com/alecthomas/atomic \
		anacrolix:btree:d86c3fa41bd8:anacrolix_btree/vendor/github.com/anacrolix/btree \
		anacrolix:chansync:v0.7.0:anacrolix_chansync/vendor/github.com/anacrolix/chansync \
		anacrolix:envpprof:v1.4.0:anacrolix_envpprof/vendor/github.com/anacrolix/envpprof \
		anacrolix:generics:15d98d46693b:anacrolix_generics/vendor/github.com/anacrolix/generics \
		anacrolix:go-libutp:v1.3.2:anacrolix_go_libutp/vendor/github.com/anacrolix/go-libutp \
		anacrolix:log:918f1157b7bb:anacrolix_log/vendor/github.com/anacrolix/log \
		anacrolix:missinggo:v1.3.0:anacrolix_missinggo/vendor/github.com/anacrolix/missinggo \
		anacrolix:mmsg:v1.0.1:anacrolix_mmsg/vendor/github.com/anacrolix/mmsg \
		anacrolix:multiless:v0.4.0:anacrolix_multiless/vendor/github.com/anacrolix/multiless \
		anacrolix:stm:v0.5.0:anacrolix_stm/vendor/github.com/anacrolix/stm \
		anacrolix:sync:d78dd1f686f1:anacrolix_sync/vendor/github.com/anacrolix/sync \
		anacrolix:torrent:v1.61.0:anacrolix_torrent/vendor/github.com/anacrolix/torrent \
		anacrolix:upnp:v0.1.4:anacrolix_upnp/vendor/github.com/anacrolix/upnp \
		anacrolix:utp:v0.1.0:anacrolix_utp/vendor/github.com/anacrolix/utp \
		armon:go-metrics:v0.4.1:armon_go_metrics/vendor/github.com/armon/go-metrics \
		asaskevich:govalidator:a9d515a09cc2:asaskevich_govalidator/vendor/github.com/asaskevich/govalidator \
		aymerick:douceur:v0.2.0:aymerick_douceur/vendor/github.com/aymerick/douceur \
		bahlo:generic-list-go:v0.2.0:bahlo_generic_list_go/vendor/github.com/bahlo/generic-list-go \
		beevik:etree:v1.6.0:beevik_etree/vendor/github.com/beevik/etree \
		benbjohnson:immutable:8932b999621d:benbjohnson_immutable/vendor/github.com/benbjohnson/immutable \
		beorn7:perks:v1.0.1:beorn7_perks/vendor/github.com/beorn7/perks \
		bits-and-blooms:bitset:v1.24.4:bits_and_blooms_bitset/vendor/github.com/bits-and-blooms/bitset \
		boltdb:bolt:v1.3.1:boltdb_bolt/vendor/github.com/boltdb/bolt \
		bradfitz:iter:e8f45d346db8:bradfitz_iter/vendor/github.com/bradfitz/iter \
		bytedance:gopkg:v0.1.3:bytedance_gopkg/vendor/github.com/bytedance/gopkg \
		bytedance:sonic:loader/v0.4.0:bytedance_sonic_loader \
		bytedance:sonic:v1.14.2:bytedance_sonic/vendor/github.com/bytedance/sonic \
		cespare:xxhash:v1.1.0:cespare_xxhash/vendor/github.com/cespare/xxhash \
		charmbracelet:bubbles:v1.0.0:charmbracelet_bubbles/vendor/github.com/charmbracelet/bubbles \
		charmbracelet:bubbletea:v1.3.10:charmbracelet_bubbletea/vendor/github.com/charmbracelet/bubbletea \
		charmbracelet:colorprofile:v0.4.1:charmbracelet_colorprofile/vendor/github.com/charmbracelet/colorprofile \
		charmbracelet:lipgloss:v1.1.0:charmbracelet_lipgloss/vendor/github.com/charmbracelet/lipgloss \
		charmbracelet:x:cellbuf/v0.0.15:charmbracelet_x_cellbuf \
		charmbracelet:x:term/v0.2.2:charmbracelet_x_term/vendor/github.com/charmbracelet/x \
		clipperhouse:displaywidth:v0.9.0:clipperhouse_displaywidth/vendor/github.com/clipperhouse/displaywidth \
		clipperhouse:stringish:v0.1.1:clipperhouse_stringish/vendor/github.com/clipperhouse/stringish \
		cloudwego:base64x:v0.1.6:cloudwego_base64x/vendor/github.com/cloudwego/base64x \
		creack:pty:v1.1.24:creack_pty/vendor/github.com/creack/pty \
		davecgh:go-spew:d8f796af33cc:davecgh_go_spew/vendor/github.com/davecgh/go-spew \
		digitalocean:go-libvirt:bae19ce5cb72:digitalocean_go_libvirt/vendor/github.com/digitalocean/go-libvirt \
		dustin:go-humanize:v1.0.1:dustin_go_humanize/vendor/github.com/dustin/go-humanize \
		edsrzf:mmap-go:v1.1.0:edsrzf_mmap_go/vendor/github.com/edsrzf/mmap-go \
		erikgeiser:coninput:1c3628e74d0f:erikgeiser_coninput/vendor/github.com/erikgeiser/coninput \
		etcd-io:bbolt:v1.4.3:etcd_io_bbolt/vendor/go.etcd.io/bbolt \
		fatih:color:v1.18.0:fatih_color/vendor/github.com/fatih/color \
		gabriel-vasile:mimetype:v1.4.12:gabriel_vasile_mimetype/vendor/github.com/gabriel-vasile/mimetype \
		gin-contrib:gzip:v1.2.5:gin_contrib_gzip/vendor/github.com/gin-contrib/gzip \
		gin-contrib:sse:v1.1.0:gin_contrib_sse/vendor/github.com/gin-contrib/sse \
		gin-contrib:static:v1.1.5:gin_contrib_static/vendor/github.com/gin-contrib/static \
		gin-gonic:gin:v1.11.0:gin_gonic_gin/vendor/github.com/gin-gonic/gin \
		go-gorm:gorm:v1.31.1:go_gorm_gorm/vendor/gorm.io/gorm \
		go-gorm:sqlite:v1.6.0:go_gorm_sqlite/vendor/gorm.io/driver/sqlite \
		go-llsqlite:adapter:7f5ce7f0c916:go_llsqlite_adapter/vendor/github.com/go-llsqlite/adapter \
		go-llsqlite:crawshaw:194977a03421:go_llsqlite_crawshaw/vendor/github.com/go-llsqlite/crawshaw \
		go-logr:logr:v1.4.3:go_logr_logr/vendor/github.com/go-logr/logr \
		go-logr:stdr:v1.2.2:go_logr_stdr/vendor/github.com/go-logr/stdr \
		go-ole:go-ole:v1.3.0:go_ole_go_ole/vendor/github.com/go-ole/go-ole \
		go-playground:locales:v0.14.1:go_playground_locales/vendor/github.com/go-playground/locales \
		go-playground:universal-translator:v0.18.1:go_playground_universal_translator/vendor/github.com/go-playground/universal-translator \
		go-webauthn:webauthn:v0.16.0:go_webauthn_webauthn/vendor/github.com/go-webauthn/webauthn \
		go-webauthn:x:v0.2.1:go_webauthn_x/vendor/github.com/go-webauthn/x \
		go-yaml:yaml:v3.0.1:go_yaml_yaml/vendor/gopkg.in/yaml.v3 \
		goccy:go-json:v0.10.5:goccy_go_json/vendor/github.com/goccy/go-json \
		goccy:go-yaml:v1.19.1:goccy_go_yaml/vendor/github.com/goccy/go-yaml \
		golang:arch:v0.23.0:golang_arch/vendor/golang.org/x/arch \
		golang:crypto:v0.53.0:golang_crypto/vendor/golang.org/x/crypto \
		golang:exp:e25ba8c21ef6:golang_exp/vendor/golang.org/x/exp \
		golang:mod:v0.36.0:golang_mod/vendor/golang.org/x/mod \
		golang:net:v0.55.0:golang_net/vendor/golang.org/x/net \
		golang:oauth2:v0.36.0:golang_oauth2/vendor/golang.org/x/oauth2 \
		golang:sync:v0.21.0:golang_sync/vendor/golang.org/x/sync \
		golang:sys:v0.46.0:golang_sys/vendor/golang.org/x/sys \
		golang:text:v0.38.0:golang_text/vendor/golang.org/x/text \
		golang:time:v0.14.0:golang_time/vendor/golang.org/x/time \
		golang:tools:v0.45.0:golang_tools/vendor/golang.org/x/tools \
		google:btree:v1.1.3:google_btree/vendor/github.com/google/btree \
		google:flatbuffers:v25.2.10:google_flatbuffers/vendor/github.com/google/flatbuffers \
		google:go-cmp:v0.7.0:google_go_cmp/vendor/github.com/google/go-cmp \
		google:go-tpm:v0.9.8:google_go_tpm/vendor/github.com/google/go-tpm \
		google:gopacket:v1.1.19:google_gopacket/vendor/github.com/google/gopacket \
		google:uuid:v1.6.0:google_uuid/vendor/github.com/google/uuid \
		gorilla:css:v1.0.1:gorilla_css/vendor/github.com/gorilla/css \
		gorilla:websocket:v1.5.3:gorilla_websocket/vendor/github.com/gorilla/websocket \
		h2non:filetype:v1.1.3:h2non_filetype/vendor/github.com/h2non/filetype \
		hashicorp:go-hclog:v1.6.3:hashicorp_go_hclog/vendor/github.com/hashicorp/go-hclog \
		hashicorp:go-immutable-radix:v1.3.1:hashicorp_go_immutable_radix/vendor/github.com/hashicorp/go-immutable-radix \
		hashicorp:go-metrics:v0.5.4:hashicorp_go_metrics/vendor/github.com/hashicorp/go-metrics \
		hashicorp:golang-lru:v1.0.2:hashicorp_golang_lru/vendor/github.com/hashicorp/golang-lru \
		hashicorp:raft-boltdb:05f9dd7a5148:hashicorp_raft_boltdb/vendor/github.com/hashicorp/raft-boltdb \
		hashicorp:raft:v1.7.3:hashicorp_raft/vendor/github.com/hashicorp/raft \
		huandu:xstrings:v1.3.2:huandu_xstrings/vendor/github.com/huandu/xstrings \
		jinzhu:inflection:v1.0.0:jinzhu_inflection/vendor/github.com/jinzhu/inflection \
		jinzhu:now:v1.1.5:jinzhu_now/vendor/github.com/jinzhu/now \
		josharian:native:v1.1.0:josharian_native/vendor/github.com/josharian/native \
		json-iterator:go:v1.1.12:json_iterator_go/vendor/github.com/json-iterator/go \
		klauspost:compress:v1.18.0:klauspost_compress/vendor/github.com/klauspost/compress \
		leodido:go-urn:v1.4.0:leodido_go_urn/vendor/github.com/leodido/go-urn \
		lucasb-eyer:go-colorful:v1.3.0:lucasb_eyer_go_colorful/vendor/github.com/lucasb-eyer/go-colorful \
		lukechampine:blake3:v1.4.1:lukechampine_blake3/vendor/lukechampine.com/blake3 \
		mackerelio:go-osstat:v0.2.6:mackerelio_go_osstat/vendor/github.com/mackerelio/go-osstat \
		maragudk:goqite:v0.3.1:maragudk_goqite/vendor/maragu.dev/goqite \
		mattn:go-colorable:v0.1.14:mattn_go_colorable/vendor/github.com/mattn/go-colorable \
		mattn:go-isatty:v0.0.20:mattn_go_isatty/vendor/github.com/mattn/go-isatty \
		mattn:go-localereader:v0.0.1:mattn_go_localereader/vendor/github.com/mattn/go-localereader \
		mattn:go-runewidth:v0.0.19:mattn_go_runewidth/vendor/github.com/mattn/go-runewidth \
		mattn:go-sqlite3:v1.14.32:mattn_go_sqlite3/vendor/github.com/mattn/go-sqlite3 \
		mdlayher:genetlink:v1.3.2:mdlayher_genetlink/vendor/github.com/mdlayher/genetlink \
		mdlayher:netlink:v1.7.2:mdlayher_netlink/vendor/github.com/mdlayher/netlink \
		mdlayher:socket:v0.5.1:mdlayher_socket/vendor/github.com/mdlayher/socket \
		microcosm-cc:bluemonday:v1.0.27:microcosm_cc_bluemonday/vendor/github.com/microcosm-cc/bluemonday \
		miekg:dns:v1.1.61:miekg_dns/vendor/github.com/miekg/dns \
		minio:sha256-simd:v1.0.1:minio_sha256_simd/vendor/github.com/minio/sha256-simd \
		modern-go:concurrent:bacd9c7ef1dd:modern_go_concurrent/vendor/github.com/modern-go/concurrent \
		modern-go:reflect2:v1.0.2:modern_go_reflect2/vendor/github.com/modern-go/reflect2 \
		mr-tron:base58:v1.2.0:mr_tron_base58/vendor/github.com/mr-tron/base58 \
		mschoch:smat:v0.2.0:mschoch_smat/vendor/github.com/mschoch/smat \
		msteinert:pam:v1.2.0:msteinert_pam/vendor/github.com/msteinert/pam \
		muesli:ansi:276c6243b2f6:muesli_ansi/vendor/github.com/muesli/ansi \
		muesli:cancelreader:v0.2.2:muesli_cancelreader/vendor/github.com/muesli/cancelreader \
		muesli:termenv:v0.16.0:muesli_termenv/vendor/github.com/muesli/termenv \
		multiformats:go-multihash:v0.2.3:multiformats_go_multihash/vendor/github.com/multiformats/go-multihash \
		multiformats:go-varint:v0.1.0:multiformats_go_varint/vendor/github.com/multiformats/go-varint \
		munnerz:goautoneg:a7dc8b61c822:munnerz_goautoneg/vendor/github.com/munnerz/goautoneg \
		natefinch:lumberjack:v2.0.0:natefinch_lumberjack/vendor/github.com/natefinch/lumberjack \
		natefinch:lumberjack:v2.2.1:natefinch_lumberjack_1/vendor/gopkg.in/natefinch/lumberjack.v2 \
		open-telemetry:opentelemetry-go-instrumentation:sdk/v1.2.1:open_telemetry_opentelemetry_go_instrumentation_sdk/vendor/go.opentelemetry.io/auto \
		open-telemetry:opentelemetry-go:v1.38.0:open_telemetry_opentelemetry_go/vendor/go.opentelemetry.io/otel \
		pion:datachannel:v1.5.9:pion_datachannel/vendor/github.com/pion/datachannel \
		pion:interceptor:v0.1.40:pion_interceptor/vendor/github.com/pion/interceptor \
		pion:logging:v0.2.4:pion_logging/vendor/github.com/pion/logging \
		pion:randutil:v0.1.0:pion_randutil/vendor/github.com/pion/randutil \
		pion:rtcp:v1.2.15:pion_rtcp/vendor/github.com/pion/rtcp \
		pion:rtp:v1.8.18:pion_rtp/vendor/github.com/pion/rtp \
		pion:sctp:v1.8.33:pion_sctp/vendor/github.com/pion/sctp \
		pkg:errors:v0.9.1:pkg_errors/vendor/github.com/pkg/errors \
		prometheus:client_golang:v1.23.2:prometheus_client_golang/vendor/github.com/prometheus/client_golang \
		prometheus:client_model:v0.6.2:prometheus_client_model/vendor/github.com/prometheus/client_model \
		prometheus:common:v0.66.1:prometheus_common/vendor/github.com/prometheus/common \
		prometheus:procfs:v0.16.1:prometheus_procfs/vendor/github.com/prometheus/procfs \
		protocolbuffers:protobuf-go:v1.36.11:protocolbuffers_protobuf_go/vendor/google.golang.org/protobuf \
		protolambda:ctxlock:v0.1.0:protolambda_ctxlock/vendor/github.com/protolambda/ctxlock \
		quic-go:qpack:v0.6.0:quic_go_qpack/vendor/github.com/quic-go/qpack \
		quic-go:quic-go:v0.59.1:quic_go_quic_go/vendor/github.com/quic-go/quic-go \
		remyoudompheng:bigfft:24d4a6f8daec:remyoudompheng_bigfft/vendor/github.com/remyoudompheng/bigfft \
		rivo:uniseg:v0.4.7:rivo_uniseg/vendor/github.com/rivo/uniseg \
		rs:dnscache:e0241e321417:rs_dnscache/vendor/github.com/rs/dnscache \
		rs:zerolog:v1.34.0:rs_zerolog/vendor/github.com/rs/zerolog \
		shirou:gopsutil:v3.21.11:shirou_gopsutil/vendor/github.com/shirou/gopsutil \
		spaolacci:murmur3:v1.1.0:spaolacci_murmur3/vendor/github.com/spaolacci/murmur3 \
		tidwall:btree:v1.8.1:tidwall_btree/vendor/github.com/tidwall/btree \
		tklauser:go-sysconf:v0.3.16:tklauser_go_sysconf/vendor/github.com/tklauser/go-sysconf \
		tklauser:numcpus:v0.11.0:tklauser_numcpus/vendor/github.com/tklauser/numcpus \
		twitchyliquid64:golang-asm:v0.15.1:twitchyliquid64_golang_asm/vendor/github.com/twitchyliquid64/golang-asm \
		wireguard:wireguard-go:12269c276173:wireguard_wireguard_go/vendor/golang.zx2c4.com/wireguard \
		WireGuard:wgctrl-go:a9ab2273dd10:wireguard_wgctrl_go/vendor/golang.zx2c4.com/wireguard/wgctrl \
		wlynxg:anet:v0.0.5:wlynxg_anet/vendor/github.com/wlynxg/anet \
		x448:float16:v0.8.4:x448_float16/vendor/github.com/x448/float16 \
		xo:terminfo:abceb7e1c41e:xo_terminfo/vendor/github.com/xo/terminfo \
		yaml:go-yaml:v2.4.2:yaml_go_yaml/vendor/go.yaml.in/yaml/v2 \
		yuin:goldmark:v1.8.7:yuin_goldmark/vendor/github.com/yuin/goldmark \
		yusufpapurcu:wmi:v1.2.4:yusufpapurcu_wmi/vendor/github.com/yusufpapurcu/wmi \
		zombiezen:go-sqlite:v0.13.1:zombiezen_go_sqlite/vendor/zombiezen.com/go/sqlite
 \
		anacrolix:dht:v2.23.0:anacrolix_dht_v2_23_0/vendor/github.com/anacrolix/dht/v2 \
		anacrolix:missinggo:v2.10.0:anacrolix_missinggo_v2_10_0/vendor/github.com/anacrolix/missinggo/v2 \
		aymanbagabas:go-osc52:v2.0.1:aymanbagabas_go_osc52_v2_0_1/vendor/github.com/aymanbagabas/go-osc52/v2 \
		cespare:xxhash:v2.3.0:cespare_xxhash_v2_3_0/vendor/github.com/cespare/xxhash/v2 \
		charmbracelet:x:ansi/v0.11.6:charmbracelet_x_ansi_v0_11_6/vendor/github.com/charmbracelet/x/ansi \
		charmbracelet:x:v0.2.2:charmbracelet_x_v0_2_2/vendor/github.com/charmbracelet/x/term \
		clipperhouse:uax29:v2.5.0:clipperhouse_uax29_v2_5_0/vendor/github.com/clipperhouse/uax29/v2 \
		coreos:go-oidc:v3.21.0:coreos_go_oidc_v3_21_0/vendor/github.com/coreos/go-oidc/v3 \
		dgraph-io:badger:v4.9.0:dgraph_io_badger_v4_9_0/vendor/github.com/dgraph-io/badger/v4 \
		dgraph-io:ristretto:v2.2.0:dgraph_io_ristretto_v2_2_0/vendor/github.com/dgraph-io/ristretto/v2 \
		fxamacker:cbor:v2.9.0:fxamacker_cbor_v2_9_0/vendor/github.com/fxamacker/cbor/v2 \
		go-jose:go-jose:v4.1.4:go_jose_go_jose_v4_1_4/vendor/github.com/go-jose/go-jose/v4 \
		go-playground:validator:v10.30.1:go_playground_validator_v10_30_1/vendor/github.com/go-playground/validator/v10 \
		go-viper:mapstructure:v2.5.0:go_viper_mapstructure_v2_5_0/vendor/github.com/go-viper/mapstructure/v2 \
		golang-jwt:jwt:v4.5.2:golang_jwt_jwt_v4_5_2/vendor/github.com/golang-jwt/jwt/v4 \
		golang-jwt:jwt:v5.3.1:golang_jwt_jwt_v5_3_1/vendor/github.com/golang-jwt/jwt/v5 \
		hashicorp:go-msgpack:v2.1.5:hashicorp_go_msgpack_v2_1_5/vendor/github.com/hashicorp/go-msgpack/v2 \
		hashicorp:raft-boltdb:v2.3.1:hashicorp_raft_boltdb_v2_3_1/vendor/github.com/hashicorp/raft-boltdb/v2 \
		klauspost:cpuid:v2.3.0:klauspost_cpuid_v2_3_0/vendor/github.com/klauspost/cpuid/v2 \
		pelletier:go-toml:v2.2.4:pelletier_go_toml_v2_2_4/vendor/github.com/pelletier/go-toml/v2 \
		pion:dtls:v3.1.10:pion_dtls_v3_1_10/vendor/github.com/pion/dtls/v3 \
		pion:ice:v4.0.2:pion_ice_v4_0_2/vendor/github.com/pion/ice/v4 \
		pion:mdns:v2.0.7:pion_mdns_v2_0_7/vendor/github.com/pion/mdns/v2 \
		pion:sdp:v3.0.9:pion_sdp_v3_0_9/vendor/github.com/pion/sdp/v3 \
		pion:srtp:v3.0.4:pion_srtp_v3_0_4/vendor/github.com/pion/srtp/v3 \
		pion:stun:v3.1.7:pion_stun_v3_1_7/vendor/github.com/pion/stun/v3 \
		pion:transport:v3.0.7:pion_transport_v3_0_7/vendor/github.com/pion/transport/v3 \
		pion:transport:v4.1.0:pion_transport_v4_1_0/vendor/github.com/pion/transport/v4 \
		pion:transport:v5.0.0:pion_transport_v5_0_0/vendor/github.com/pion/transport/v5 \
		pion:turn:v4.0.0:pion_turn_v4_0_0/vendor/github.com/pion/turn/v4 \
		pion:webrtc:v4.0.0:pion_webrtc_v4_0_0/vendor/github.com/pion/webrtc/v4 \
		ugorji:go:codec/v1.3.1:ugorji_go_codec_v1_3_1/vendor/github.com/ugorji/go/codec \
		urfave:cli:v3.10.1:urfave_cli_v3_10_1/vendor/github.com/urfave/cli/v3 \
		vmihailenco:msgpack:v5.4.1:vmihailenco_msgpack_v5_4_1/vendor/github.com/vmihailenco/msgpack/v5 \
		open-telemetry:opentelemetry-go-instrumentation:sdk/v1.2.1:open_telemetry_opentelemetry_go_instrumentation_sdk_v1_2_1/vendor/go.opentelemetry.io/auto/sdk \
		open-telemetry:opentelemetry-go:metric/v1.38.0:open_telemetry_opentelemetry_go_metric_v1_38_0/vendor/go.opentelemetry.io/otel/metric \
		open-telemetry:opentelemetry-go:trace/v1.38.0:open_telemetry_opentelemetry_go_trace_v1_38_0/vendor/go.opentelemetry.io/otel/trace \
		anacrolix:missinggo:255e90369ecc9c867bf75bb85218e90d58bf1558:anacrolix_missinggo_perf/vendor/github.com/anacrolix/missinggo/perf \
		cavaliergopher:grab:v3.0.1:cavaliergopher_grab_v3_0_1/vendor/github.com/cavaliergopher/grab/v3 \
		robfig:cron:v3.0.1:robfig_cron_v3_0_1/vendor/github.com/robfig/cron/v3 \
		vmihailenco:tagparser:v2.0.0:vmihailenco_tagparser_v2_0_0/vendor/github.com/vmihailenco/tagparser/v2 \
GL_TUPLE=	\
		cznic:libc:1e22c18cf2de8aa86d5b19b165f354f99c70479c:cznic_libc/vendor/modernc.org/libc \
		cznic:mathutil:b13e5b5643328f15fd2fcedc85f647f0d8f9180f:cznic_mathutil/vendor/modernc.org/mathutil \
		cznic:memory:93bf078bc8d6adb7f31db2b81355b62eb168b17f:cznic_memory/vendor/modernc.org/memory \
		cznic:sqlite:df33b8d15107f3cc777799c0fe105f74ef499e62:cznic_sqlite/vendor/modernc.org/sqlite



















post-extract:
	@${RM} -r ${WRKSRC}/vendor/github.com/bytedance/sonic/loader
	@${RLN} ${WRKSRC_bytedance_sonic_loader}/loader ${WRKSRC}/vendor/github.com/bytedance/sonic/loader
	@${RM} -r ${WRKSRC}/vendor/github.com/charmbracelet/x/cellbuf
	@${RLN} ${WRKSRC_charmbracelet_x_cellbuf}/cellbuf ${WRKSRC}/vendor/github.com/charmbracelet/x/cellbuf
	@${RLN} ${WRKSRC_charmbracelet_x_ansi_v0_11_6}/ansi ${WRKSRC}/vendor/github.com/charmbracelet/x/ansi
	@${RLN} ${WRKSRC_charmbracelet_x_v0_2_2}/term ${WRKSRC}/vendor/github.com/charmbracelet/x/term
	@${RLN} ${WRKSRC_ugorji_go_codec_v1_3_1}/codec ${WRKSRC}/vendor/github.com/ugorji/go/codec
	@${RLN} ${WRKSRC_open_telemetry_opentelemetry_go_instrumentation_sdk_v1_2_1}/sdk ${WRKSRC}/vendor/go.opentelemetry.io/auto/sdk
	@${RLN} ${WRKSRC_open_telemetry_opentelemetry_go_metric_v1_38_0}/metric ${WRKSRC}/vendor/go.opentelemetry.io/otel/metric
	@${RLN} ${WRKSRC_open_telemetry_opentelemetry_go_trace_v1_38_0}/trace ${WRKSRC}/vendor/go.opentelemetry.io/otel/trace
	@${RLN} ${WRKSRC_anacrolix_missinggo_perf}/perf ${WRKSRC}/vendor/github.com/anacrolix/missinggo/perf
	@${RM} -r ${WRKSRC}/internal/assets/web-files
	@${MV} ${WRKDIR}/web-files ${WRKSRC}/internal/assets/
	@${CP} ${WRKDIR}/CSMWrap.iso.gz ${WRKDIR}/CSMWrap-build-manifest.json ${WRKSRC}/internal/assets/csmwrap/

do-install:
	${MKDIR} ${STAGEDIR}${ETCDIR}
	${MKDIR} ${STAGEDIR}/var/db/sylve
	${INSTALL_PROGRAM} ${WRKDIR}/bin/sylve ${STAGEDIR}${PREFIX}/sbin/sylve
	${INSTALL_DATA} ${WRKSRC}/config.example.json ${STAGEDIR}${ETCDIR}/config.json.sample

.include <bsd.port.mk>
