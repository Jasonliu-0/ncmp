import requests


def publish_song_comment(session: requests.Session, logger, signer, resource_id: int = None, content: str = "", thread_id: str = None) -> bool:
    """调用网易云 weapi 接口在歌曲评论区发布评论。

    参数说明：
    - session: 复用的会话，需已携带 MUSIC_U/__csrf Cookie。
    - logger: 日志实例，需实现 info/warning 方法。
    - signer: 传入现有 Signer 实例，用于复用加密参数生成。
    - resource_id: 歌曲的资源 ID（work.resourceId）。
    - thread_id: 若已从任务数据拿到线程 ID（如 task.songCommentInfo.threadId），可直接传入覆盖。
    - content: 评论文本。

    返回：
    - True 表示接口返回 code=200；False 表示失败或异常。
    """
    try:
        if not content:
            return False

        csrf = str(session.cookies["__csrf"])  # 若缺失将抛异常，便于调用方定位
        if not thread_id:
            if not resource_id:
                return False
            thread_id = f"R_SO_4_{resource_id}"

        data = {
            "threadId": thread_id,
            "content": content,
            "csrf_token": csrf,
        }
        params = {
            "params": signer._get_params(data),
            "encSecKey": signer._get_enc_sec_key(),
        }

        resp = session.post(
            url=f"https://music.163.com/weapi/resource/comments/add?csrf_token={csrf}",
            data=params,
            headers={"Referer": "https://music.163.com/"},
        ).json()

        if resp.get("code") == 200:
            comment_id = (resp.get("comment") or {}).get("commentId") or resp.get("commentId")
            if comment_id:
                logger.info(f"评论发布成功，commentId={comment_id}")
            else:
                logger.info("评论发布成功")
            return True

        msg = resp.get("message") or resp.get("msg") or "未知错误"
        logger.warning(f"评论发布失败：{msg}")
        return False

    except Exception as e:
        logger.warning(f"发布评论时出现异常：{str(e)}")
        return False
