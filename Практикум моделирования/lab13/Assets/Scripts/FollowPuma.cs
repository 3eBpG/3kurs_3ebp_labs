using UnityEngine;

public class FollowPuma : MonoBehaviour
{
    public Transform targetPuma;

    public float rotateSpeed = 25f;
    public float left_lim = -160f;
    public float right_lim = 160f;

    // угол поворота колонны для передачи в FollowPumaIK
    public float angleColumn = 10f;

    // флаг разрешения движения
    public bool movePath = false;

    void FixedUpdate()
    {
        if (!movePath || targetPuma == null) return;

        Vector3 targetPumaPos = targetPuma.position;
        targetPumaPos.y = transform.position.y;

        Vector3 targetDirection = targetPumaPos - transform.position;
        // рука твоей модели направлена вдоль локальной оси +X
        Vector3 columnDirection = transform.right;

        float angleBetween = -Vector3.SignedAngle(targetDirection, columnDirection, Vector3.up);
        angleColumn = angleBetween;

        if (angleBetween < -0.5f)
        {
            transform.Rotate(Vector3.down * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.y <= (360f + left_lim) && angles.y > right_lim + 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, 360f + left_lim, angles.z);
                transform.localRotation = _localRotation;
            }
        }

        if (angleBetween > 0.5f)
        {
            transform.Rotate(Vector3.up * rotateSpeed * Time.fixedDeltaTime, Space.Self);
            var _localRotation = transform.localRotation;
            Vector3 angles = _localRotation.eulerAngles;

            if (angles.y >= right_lim && angles.y < (360f + left_lim) - 1f)
            {
                _localRotation.eulerAngles = new Vector3(angles.x, right_lim, angles.z);
                transform.localRotation = _localRotation;
            }
        }
    }
}