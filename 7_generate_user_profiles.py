"""Generate profiles, retain validation failures, and explicitly repair failed records."""
import argparse
import json
import os
from pathlib import Path

from dotenv import load_dotenv

import graph_lib
import contents_lib as cl


def write_review(path, request, profile, text):
    lines = [
        f"사용자 {request['user_id']} / {request['stage']}",
        f"프로필 기준 시각: {request['cutoff']}",
        "", "추천용 자연어 프로필", text or "사용 가능한 관심 근거 없음",
    ]
    for field, title in (("interests", "관심 주제"),
                         ("preferences", "명시적 선호·독서 목적"),
                         ("negative_preferences", "부정 의견과 범위")):
        lines.extend(["", title])
        for item in profile[field]:
            lines.append("- " + item["text"])
            lines.append("  근거: " + ", ".join(item["evidence_ids"]))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def save_success(output, request, saved):
    path = output / "profiles" / f"{request['profile_key']}.json"
    text = cl.profile_text(saved["profile"], request["evidence"])
    saved["embedding_text"] = text
    cl.write_json(path, saved)
    write_review(path.with_suffix(".txt"), request, saved["profile"], text)
    failure_path = output / "failed_profiles" / path.name
    if failure_path.exists():
        failure = cl.read_json(failure_path)
        failure["status"] = "resolved"
        failure["resolved_profile"] = str(path)
        cl.write_json(failure_path, failure)
    print(f"Saved: {request['stage']} / {request['user_id']} -> {path.with_suffix('.txt')}", flush=True)


def record_failure(output, request, raw, profile, errors, model, usage, previous=None):
    """Keep editable latest profile and immutable history of original API attempts."""
    path = output / "failed_profiles" / f"{request['profile_key']}.json"
    history = list((previous or {}).get("attempts", []))
    history.append({"raw_response": raw, "profile": profile, "errors": errors,
                    "model": model, "usage": usage})
    failure = {
        "status": "failed", "profile_key": request["profile_key"],
        "stage": request["stage"], "user_id": request["user_id"], "cutoff": request["cutoff"],
        "allowed_evidence_ids": [r["id"] for r in request["evidence"]],
        "profile": profile, "errors": errors, "attempts": history,
    }
    cl.write_json(path, failure)
    print(f"Failed: {request['stage']} / {request['user_id']} -> {path}", flush=True)
    for error in errors:
        print("  " + error, flush=True)


def generate_one(client, settings, request, output, previous=None):
    messages = list(request["messages"])
    if previous:
        raw = previous["attempts"][-1]["raw_response"]
        # Revalidate the editable response so correction advice reflects manual edits.
        errors = cl.profile_errors(previous.get("profile"), request["evidence"])
        messages.extend([
            {"role": "assistant", "content": json.dumps(previous["profile"], ensure_ascii=False)
             if previous.get("profile") is not None else (raw or "{}")},
            {"role": "user", "content": json.dumps({
                "instruction": "검증 오류에 해당하는 항목만 수정하세요. 정상 항목은 유지하세요. "
                               "근거 ID를 추측하지 말고 입력 evidence에서 확인하세요. "
                               "근거 없는 항목은 제거하고 수정된 전체 한국어 JSON을 반환하세요. interests, preferences, negative_preferences 세 필드는 반드시 모두 포함하고 항목이 없는 필드도 빈 배열 []로 유지하세요.",
                "validation_errors": errors or previous["errors"],
                "allowed_evidence_ids": [r["id"] for r in request["evidence"]],
                "allowed_evidence_actions": {r["id"]: sorted({a["type"] for a in r.get("actions", [])}) for r in request["evidence"]},
            }, ensure_ascii=False)},
        ])
    response = client.chat.completions.create(
        model=settings["llm_model"], messages=messages,
        response_format={"type": "json_object"}, temperature=0)
    choice = response.choices[0]
    raw = choice.message.content
    usage = response.usage.model_dump() if response.usage else None
    profile = None
    errors = []
    if choice.finish_reason != "stop":
        errors.append(f"response.finish_reason: {choice.finish_reason}")
    try:
        profile = cl.canonicalize_profile(json.loads(raw), request["evidence"])
    except (ValueError, TypeError) as error:
        errors.append(f"response: invalid JSON ({error})")
    if settings.get('profile_format') == 'structured_v2' and (not isinstance(profile,dict) or profile.get('schema_version')!='structured_v2'):
        errors.append('schema_version: expected structured_v2')
    if not errors or profile is not None:
        errors.extend(cl.profile_errors(profile, request["evidence"]))
    if errors:
        record_failure(output, request, raw, profile, errors, response.model, usage, previous)
        return False
    save_success(output, request, {"profile_key": request["profile_key"], "model": response.model,
                                  "profile": profile, "usage": usage})
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("config", nargs="?", default="contents_config.json")
    ap.add_argument("--limit", type=int, help="Maximum API calls (or local revalidations)")
    ap.add_argument("--stage", choices=["all", "val", "test"], default="all")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--retry-failed", action="store_true",
                      help="Only repair recorded failures, one API call per failed profile")
    mode.add_argument("--accept-fixed", action="store_true",
                      help="Validate edited failed_profiles JSON locally without an API call")
    ap.add_argument("--profile-key", help="Restrict to one exact profile key")
    args = ap.parse_args()
    if args.limit is not None and args.limit < 0:
        ap.error("--limit must be nonnegative")
    load_dotenv(Path(__file__).resolve().parent / ".env", override=False)
    config = graph_lib.load_config(args.config)
    settings = config["contents"]
    output = Path(settings["output_dir"])
    requests = [r for r in cl.load_requests(config)
                if (args.stage == "all" or (args.stage == "test" and r["stage"] == "test")
                    or (args.stage == "val" and r["stage"].startswith("val")))
                and (not args.profile_key or args.profile_key == r["profile_key"])]
    # Shared input across folds is generated once per invocation, even on failure.
    requests = list({r["profile_key"]: r for r in reversed(requests)}.values())
    client = None
    attempts = successes = failed = skipped = 0
    for request in requests:
        key = request["profile_key"]
        path = output / "profiles" / f"{key}.json"
        failure_path = output / "failed_profiles" / f"{key}.json"
        previous = cl.read_json(failure_path) if failure_path.exists() else None
        if path.exists():
            saved = cl.read_json(path)
            errors = cl.profile_errors(saved.get("profile"), request["evidence"])
            if not errors:
                # Also restore human-readable files for old cached profiles.
                save_success(output, request, saved)
                skipped += 1
                continue
            # Preserve invalid legacy cache as a failure, but leave original file intact.
            if previous is None:
                record_failure(output, request, json.dumps(saved.get("profile"), ensure_ascii=False),
                               saved.get("profile"), errors, saved.get("model"), saved.get("usage"))
                previous = cl.read_json(failure_path)
        if args.retry_failed or args.accept_fixed:
            if not previous or previous["status"] != "failed":
                continue
        elif previous and previous["status"] == "failed":
            skipped += 1
            continue
        if args.limit is not None and attempts >= args.limit:
            break
        if args.accept_fixed:
            attempts += 1
            previous["profile"] = cl.canonicalize_profile(previous.get("profile"))
            errors = cl.profile_errors(previous.get("profile"), request["evidence"])
            if errors:
                previous["errors"] = errors
                cl.write_json(failure_path, previous)
                print(f"Still invalid: {failure_path}: {errors}", flush=True)
                failed += 1
                continue
            save_success(output, request, {
                "profile_key": key, "profile": previous["profile"],
                "model": previous["attempts"][-1]["model"], "manually_corrected": True})
            successes += 1
            continue
        if not request["evidence"]:
            profile = {"interests": [], "preferences": [], "negative_preferences": []}
            if settings.get('profile_format')=='structured_v2':profile['schema_version']='structured_v2'
            save_success(output, request, {"profile_key": key, "profile": profile})
            continue
        if client is None:
            if not os.getenv("OPENAI_API_KEY"):
                raise SystemExit("프로젝트 .env에 OPENAI_API_KEY를 설정하세요.")
            from openai import OpenAI
            client = OpenAI(max_retries=0, timeout=90)
        attempts += 1
        if generate_one(client, settings, request, output, previous if args.retry_failed else None):
            successes += 1
        else:
            failed += 1
    print(f"Attempts={attempts}, succeeded={successes}, failed={failed}, cached/skipped={skipped}")
    print(f"Profiles: {output / 'profiles'}; failures: {output / 'failed_profiles'}")


if __name__ == "__main__":
    main()
